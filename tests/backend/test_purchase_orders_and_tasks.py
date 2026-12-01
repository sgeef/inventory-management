"""
Tests for purchase order and task API endpoints.
"""
from datetime import date, timedelta

import pytest

import main


@pytest.fixture(autouse=True)
def reset_stores():
    """Restore the in-memory purchase order and task stores around each test."""
    original_pos = list(main.purchase_orders)
    main.tasks.clear()
    yield
    main.purchase_orders[:] = original_pos
    main.tasks.clear()


def _po_payload(**overrides):
    payload = {
        "backlog_item_id": "1",
        "supplier_name": "Acme Supply Co",
        "quantity": 350,
        "unit_cost": 6.4,
        "expected_delivery_date": (date.today() + timedelta(days=7)).isoformat(),
        "notes": "Expedite",
    }
    payload.update(overrides)
    return payload


class TestPurchaseOrderEndpoints:
    """Test suite for /api/purchase-orders."""

    def test_backlog_includes_purchase_order_id(self, client):
        """Test that backlog items expose a null purchase_order_id before any PO."""
        data = client.get("/api/backlog").json()
        assert len(data) > 0
        for item in data:
            assert "purchase_order_id" in item
            assert item["purchase_order_id"] is None
            assert item["has_purchase_order"] is False

    def test_create_purchase_order(self, client):
        """Test creating a purchase order for a backlog item."""
        payload = _po_payload()
        response = client.post("/api/purchase-orders", json=payload)
        assert response.status_code == 201

        po = response.json()
        assert po["id"].startswith("PO-")
        assert po["status"] == "Pending"
        for key in ("backlog_item_id", "supplier_name", "quantity", "unit_cost",
                    "expected_delivery_date", "notes"):
            assert po[key] == payload[key]
        assert "T" in po["created_date"]

    def test_backlog_reflects_created_purchase_order(self, client):
        """Test that the backlog links to the created purchase order."""
        po = client.post("/api/purchase-orders", json=_po_payload()).json()

        items = {b["id"]: b for b in client.get("/api/backlog").json()}
        assert items["1"]["has_purchase_order"] is True
        assert items["1"]["purchase_order_id"] == po["id"]
        assert items["2"]["purchase_order_id"] is None

    def test_get_purchase_order_by_backlog_item(self, client):
        """Test retrieving a purchase order by its backlog item."""
        created = client.post("/api/purchase-orders", json=_po_payload()).json()

        response = client.get("/api/purchase-orders/1")
        assert response.status_code == 200
        assert response.json() == created

    def test_get_nonexistent_purchase_order(self, client):
        """Test retrieving a purchase order that doesn't exist."""
        response = client.get("/api/purchase-orders/1")
        assert response.status_code == 404
        assert "detail" in response.json()

    def test_duplicate_purchase_order_rejected(self, client):
        """Test that a backlog item can only have one purchase order."""
        assert client.post("/api/purchase-orders", json=_po_payload()).status_code == 201
        response = client.post("/api/purchase-orders", json=_po_payload())
        assert response.status_code == 409
        assert len(main.purchase_orders) == 1

    def test_unknown_backlog_item_rejected(self, client):
        """Test creating a purchase order for an unknown backlog item."""
        response = client.post("/api/purchase-orders", json=_po_payload(backlog_item_id="nonexistent-999"))
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_purchase_order_ids_are_sequential(self, client):
        """Test that purchase order IDs increment."""
        first = client.post("/api/purchase-orders", json=_po_payload(backlog_item_id="1")).json()
        second = client.post("/api/purchase-orders", json=_po_payload(backlog_item_id="2")).json()
        assert first["id"] == "PO-0001"
        assert second["id"] == "PO-0002"

    @pytest.mark.parametrize("overrides", [
        {"quantity": 0},
        {"quantity": -5},
        {"unit_cost": 0},
        {"supplier_name": ""},
        {"supplier_name": "   "},
        {"expected_delivery_date": "not-a-date"},
        {"expected_delivery_date": "2025-13-01"},
        {"expected_delivery_date": "20250101"},
    ])
    def test_invalid_purchase_order_rejected(self, client, overrides):
        """Test that invalid purchase order payloads return 422."""
        response = client.post("/api/purchase-orders", json=_po_payload(**overrides))
        assert response.status_code == 422
        assert main.purchase_orders == []


class TestTaskEndpoints:
    """Test suite for /api/tasks."""

    def test_get_tasks_initially_empty(self, client):
        """Test that the task list starts empty."""
        response = client.get("/api/tasks")
        assert response.status_code == 200
        assert response.json() == []

    def test_create_task(self, client):
        """Test creating a task."""
        response = client.post("/api/tasks", json={
            "title": "  Review Q4 stock  ", "priority": "high", "dueDate": "2026-12-15",
        })
        assert response.status_code == 201

        task = response.json()
        assert task["title"] == "Review Q4 stock"
        assert task["priority"] == "high"
        assert task["dueDate"] == "2026-12-15"
        assert task["status"] == "pending"
        assert isinstance(task["id"], str)

    def test_tasks_listed_newest_first(self, client):
        """Test that tasks are listed newest first."""
        first = client.post("/api/tasks", json={"title": "A", "dueDate": "2026-12-15"}).json()
        second = client.post("/api/tasks", json={"title": "B", "dueDate": "2026-12-16"}).json()

        ids = [t["id"] for t in client.get("/api/tasks").json()]
        assert ids == [second["id"], first["id"]]
        assert first["priority"] == "medium"

    def test_toggle_task(self, client):
        """Test toggling a task between pending and completed."""
        task = client.post("/api/tasks", json={"title": "A", "dueDate": "2026-12-15"}).json()

        response = client.patch(f"/api/tasks/{task['id']}")
        assert response.status_code == 200
        assert response.json()["status"] == "completed"

        assert client.patch(f"/api/tasks/{task['id']}").json()["status"] == "pending"

    def test_delete_task(self, client):
        """Test deleting a task."""
        task = client.post("/api/tasks", json={"title": "A", "dueDate": "2026-12-15"}).json()

        response = client.delete(f"/api/tasks/{task['id']}")
        assert response.status_code == 204
        assert client.get("/api/tasks").json() == []

    @pytest.mark.parametrize("method", ["patch", "delete"])
    def test_nonexistent_task(self, client, method):
        """Test toggling or deleting a task that doesn't exist."""
        response = getattr(client, method)("/api/tasks/nonexistent-999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    @pytest.mark.parametrize("payload", [
        {"title": "", "dueDate": "2026-12-15"},
        {"title": "   ", "dueDate": "2026-12-15"},
        {"title": "A", "dueDate": "tomorrow"},
        {"title": "A", "dueDate": "2026-12-15", "priority": "urgent"},
        {"title": "A"},
        {"dueDate": "2026-12-15"},
    ])
    def test_invalid_task_rejected(self, client, payload):
        """Test that invalid task payloads return 422."""
        response = client.post("/api/tasks", json=payload)
        assert response.status_code == 422
        assert main.tasks == []
