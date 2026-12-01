"""
Tests for backend hardening: month filter, pagination, store caps,
input length limits, gzip compression and the docs toggle.
"""
import importlib.util
from datetime import date, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import main
from mock_data import orders as all_orders

SERVER_DIR = Path(__file__).parent.parent.parent / "server"
FUTURE_DATE = (date.today() + timedelta(days=30)).isoformat()


@pytest.fixture(autouse=True)
def reset_stores():
    """Keep the in-memory task and restocking stores isolated per test."""
    main.tasks.clear()
    main.submitted_orders.clear()
    yield
    main.tasks.clear()
    main.submitted_orders.clear()


class TestMonthFilter:
    """Month filter matches year-month exactly and supports quarters."""

    def test_month_filter_exact_match(self, client):
        """Test that month=2025-01 returns only January 2025 orders."""
        response = client.get("/api/orders?month=2025-01")
        assert response.status_code == 200
        data = response.json()
        expected = [o for o in all_orders if o["order_date"][:7] == "2025-01"]
        assert len(data) == len(expected)
        for order in data:
            assert order["order_date"][:7] == "2025-01"

    def test_month_filter_partial_month_matches_nothing(self, client):
        """Test that month=2025-1 no longer substring-matches October to December."""
        assert any(o["order_date"].startswith("2025-1") for o in all_orders)
        response = client.get("/api/orders?month=2025-1")
        assert response.status_code == 200
        assert response.json() == []

    def test_month_filter_does_not_match_day(self, client):
        """Test that a value matching only the day/time part of a date matches nothing."""
        response = client.get("/api/orders?month=01T")
        assert response.status_code == 200
        assert response.json() == []

    @pytest.mark.parametrize("quarter,months", [
        ("Q1-2025", {"2025-01", "2025-02", "2025-03"}),
        ("Q4-2025", {"2025-10", "2025-11", "2025-12"}),
    ])
    def test_quarter_filter(self, client, quarter, months):
        """Test that quarter filters return orders from exactly that quarter."""
        response = client.get(f"/api/orders?month={quarter}")
        assert response.status_code == 200
        data = response.json()
        expected = [o for o in all_orders if o["order_date"][:7] in months]
        assert len(data) == len(expected) > 0
        for order in data:
            assert order["order_date"][:7] in months

    def test_month_all_returns_everything(self, client):
        """Test that month=all applies no month filter."""
        response = client.get("/api/orders?month=all")
        assert response.status_code == 200
        assert len(response.json()) == len(all_orders)

    def test_filter_by_month_handles_missing_date(self):
        """Test that items without order_date are excluded rather than erroring."""
        items = [{"order_date": None}, {}, {"order_date": "2025-03-04T00:00:00"}]
        assert main.filter_by_month(items, "2025-03") == [items[2]]
        assert main.filter_by_month(items, "Q1-2025") == [items[2]]


class TestPagination:
    """Optional limit/offset on list endpoints."""

    def test_orders_without_params_returns_all(self, client):
        """Test that omitting limit/offset keeps the previous behaviour."""
        response = client.get("/api/orders")
        assert response.status_code == 200
        assert len(response.json()) == len(all_orders)
        assert response.headers["x-total-count"] == str(len(all_orders))

    def test_orders_limit_and_offset(self, client):
        """Test that limit/offset slice the filtered orders."""
        full = client.get("/api/orders").json()
        response = client.get("/api/orders?limit=5&offset=3")
        assert response.status_code == 200
        assert [o["id"] for o in response.json()] == [o["id"] for o in full[3:8]]
        assert response.headers["x-total-count"] == str(len(full))

    def test_orders_pagination_applies_after_filters(self, client):
        """Test that pagination slices the filtered list and reports its total."""
        filtered = client.get("/api/orders?warehouse=Tokyo").json()
        response = client.get("/api/orders?warehouse=Tokyo&limit=2")
        assert [o["id"] for o in response.json()] == [o["id"] for o in filtered[:2]]
        assert response.headers["x-total-count"] == str(len(filtered))

    def test_offset_past_end_returns_empty(self, client):
        """Test that an offset beyond the list returns an empty page."""
        response = client.get(f"/api/orders?offset={len(all_orders) + 10}")
        assert response.status_code == 200
        assert response.json() == []

    @pytest.mark.parametrize("query", ["limit=0", "limit=-1", "limit=1001", "offset=-1", "limit=abc"])
    def test_invalid_pagination_params_rejected(self, client, query):
        """Test that out-of-range pagination params return 422."""
        response = client.get(f"/api/orders?{query}")
        assert response.status_code == 422

    def test_tasks_pagination(self, client):
        """Test limit/offset on tasks, which are returned newest first."""
        for i in range(5):
            client.post("/api/tasks", json={"title": f"Task {i}", "dueDate": FUTURE_DATE})
        assert len(client.get("/api/tasks").json()) == 5

        response = client.get("/api/tasks?limit=2&offset=1")
        assert response.status_code == 200
        assert [t["title"] for t in response.json()] == ["Task 3", "Task 2"]
        assert response.headers["x-total-count"] == "5"

    def test_submitted_orders_pagination(self, client):
        """Test limit/offset on submitted restocking orders, newest first."""
        for _ in range(3):
            assert client.post("/api/restocking/orders", json={"budget": 5000}).status_code == 201
        assert len(client.get("/api/restocking/orders").json()) == 3

        response = client.get("/api/restocking/orders?limit=1&offset=1")
        assert response.status_code == 200
        assert [o["id"] for o in response.json()] == ["2"]
        assert response.headers["x-total-count"] == "3"


class TestStoreCaps:
    """In-memory stores reject writes with 429 once full."""

    def test_task_store_cap(self, client, monkeypatch):
        """Test that creating a task beyond MAX_TASKS returns 429 and keeps existing tasks."""
        monkeypatch.setattr(main, "MAX_TASKS", 2)
        payload = {"title": "Task", "dueDate": FUTURE_DATE}
        assert client.post("/api/tasks", json=payload).status_code == 201
        assert client.post("/api/tasks", json=payload).status_code == 201

        response = client.post("/api/tasks", json=payload)
        assert response.status_code == 429
        assert "limit" in response.json()["detail"].lower()
        assert len(main.tasks) == 2

    def test_task_store_frees_after_delete(self, client, monkeypatch):
        """Test that deleting a task makes room for a new one."""
        monkeypatch.setattr(main, "MAX_TASKS", 1)
        payload = {"title": "Task", "dueDate": FUTURE_DATE}
        task_id = client.post("/api/tasks", json=payload).json()["id"]
        assert client.post("/api/tasks", json=payload).status_code == 429
        assert client.delete(f"/api/tasks/{task_id}").status_code == 204
        assert client.post("/api/tasks", json=payload).status_code == 201

    def test_submitted_orders_store_cap(self, client, monkeypatch):
        """Test that submitting beyond MAX_SUBMITTED_ORDERS returns 429."""
        monkeypatch.setattr(main, "MAX_SUBMITTED_ORDERS", 1)
        assert client.post("/api/restocking/orders", json={"budget": 5000}).status_code == 201

        response = client.post("/api/restocking/orders", json={"budget": 5000})
        assert response.status_code == 429
        assert "limit" in response.json()["detail"].lower()
        assert len(main.submitted_orders) == 1


class TestInputLimits:
    """Overlong inputs are rejected with 422 and 404s don't echo IDs."""

    @pytest.mark.parametrize("path", ["/api/orders", "/api/inventory", "/api/reports/quarterly", "/api/reports/monthly-trends"])
    @pytest.mark.parametrize("param", ["warehouse", "category"])
    def test_overlong_filter_rejected(self, client, path, param):
        """Test that warehouse/category filters over the length limit are rejected."""
        response = client.get(path, params={param: "x" * (main.MAX_FILTER_LENGTH + 1)})
        assert response.status_code == 422

    @pytest.mark.parametrize("param,limit", [("status", main.MAX_FILTER_LENGTH), ("month", main.MAX_MONTH_LENGTH)])
    def test_overlong_status_and_month_rejected(self, client, param, limit):
        """Test that status and month filters over the length limit are rejected."""
        response = client.get("/api/orders", params={param: "x" * (limit + 1)})
        assert response.status_code == 422

    def test_filter_at_limit_accepted(self, client):
        """Test that a filter exactly at the length limit is accepted."""
        response = client.get("/api/orders", params={"warehouse": "x" * main.MAX_FILTER_LENGTH})
        assert response.status_code == 200
        assert response.json() == []

    def test_overlong_backlog_item_id_rejected(self, client):
        """Test that an overlong backlog_item_id in a PO request is rejected."""
        response = client.post("/api/purchase-orders", json={
            "backlog_item_id": "x" * (main.MAX_ID_LENGTH + 1),
            "supplier_name": "Acme",
            "quantity": 1,
            "unit_cost": 1.0,
            "expected_delivery_date": FUTURE_DATE,
        })
        assert response.status_code == 422

    @pytest.mark.parametrize("path", ["/api/orders/{}", "/api/inventory/{}", "/api/purchase-orders/{}"])
    def test_overlong_path_id_rejected(self, client, path):
        """Test that overlong path IDs are rejected."""
        response = client.get(path.format("x" * (main.MAX_ID_LENGTH + 1)))
        assert response.status_code == 422

    @pytest.mark.parametrize("method,path", [
        ("get", "/api/purchase-orders/secret-id-123"),
        ("patch", "/api/tasks/secret-id-123"),
        ("delete", "/api/tasks/secret-id-123"),
    ])
    def test_404_does_not_echo_id(self, client, method, path):
        """Test that not-found messages are generic and don't reflect the ID."""
        response = getattr(client, method)(path)
        assert response.status_code == 404
        detail = response.json()["detail"]
        assert "not found" in detail.lower()
        assert "secret-id-123" not in detail

    def test_unknown_backlog_item_404_does_not_echo_id(self, client):
        """Test that creating a PO for an unknown backlog item returns a generic 404."""
        response = client.post("/api/purchase-orders", json={
            "backlog_item_id": "secret-id-123",
            "supplier_name": "Acme",
            "quantity": 1,
            "unit_cost": 1.0,
            "expected_delivery_date": FUTURE_DATE,
        })
        assert response.status_code == 404
        assert "secret-id-123" not in response.json()["detail"]


class TestGzip:
    """Responses are gzip compressed above the size threshold."""

    def test_large_response_is_gzipped(self, client):
        """Test that a large response is gzip encoded when the client accepts it."""
        response = client.get("/api/orders", headers={"Accept-Encoding": "gzip"})
        assert response.status_code == 200
        assert response.headers.get("content-encoding") == "gzip"
        assert len(response.json()) == len(all_orders)

    def test_small_response_not_gzipped(self, client):
        """Test that responses under the minimum size are not compressed."""
        response = client.get("/", headers={"Accept-Encoding": "gzip"})
        assert response.status_code == 200
        assert "content-encoding" not in response.headers

    def test_no_gzip_without_accept_encoding(self, client):
        """Test that responses are not compressed when the client doesn't ask."""
        response = client.get("/api/orders", headers={"Accept-Encoding": "identity"})
        assert "content-encoding" not in response.headers


def _load_app(monkeypatch, enable_docs):
    """Import a fresh copy of server/main.py with ENABLE_DOCS set (or unset)."""
    if enable_docs is None:
        monkeypatch.delenv("ENABLE_DOCS", raising=False)
    else:
        monkeypatch.setenv("ENABLE_DOCS", enable_docs)
    spec = importlib.util.spec_from_file_location("main_docs_check", SERVER_DIR / "main.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.app


class TestDocsToggle:
    """ENABLE_DOCS controls /docs, /redoc and /openapi.json."""

    @pytest.mark.parametrize("value", [None, "1", "true"])
    def test_docs_enabled(self, monkeypatch, value):
        """Test that docs are served by default and when explicitly enabled."""
        with TestClient(_load_app(monkeypatch, value)) as c:
            assert c.get("/docs").status_code == 200
            assert c.get("/redoc").status_code == 200
            assert c.get("/openapi.json").status_code == 200

    @pytest.mark.parametrize("value", ["0", "false", "off"])
    def test_docs_disabled(self, monkeypatch, value):
        """Test that docs are hidden when ENABLE_DOCS is falsy."""
        with TestClient(_load_app(monkeypatch, value)) as c:
            assert c.get("/docs").status_code == 404
            assert c.get("/redoc").status_code == 404
            assert c.get("/openapi.json").status_code == 404
            assert c.get("/api/orders").status_code == 200
