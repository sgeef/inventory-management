"""
Tests for restocking API endpoints.
"""
from datetime import datetime, timedelta

import pytest

import main

TREND_ORDER = {"increasing": 0, "stable": 1, "decreasing": 2}


@pytest.fixture(autouse=True)
def reset_submitted_orders():
    """Clear the in-memory submitted orders store around each test."""
    main.submitted_orders.clear()
    yield
    main.submitted_orders.clear()


def _gap(item):
    return item["forecasted_demand"] - item["current_demand"]


class TestDemandForecastFields:
    """The demand forecast exposes restocking inputs."""

    def test_demand_includes_unit_cost_and_lead_time(self, client):
        response = client.get("/api/demand")
        assert response.status_code == 200
        for forecast in response.json():
            assert forecast["unit_cost"] > 0
            assert isinstance(forecast["lead_time_days"], int)
            assert forecast["lead_time_days"] > 0


class TestRestockRecommendations:
    """Test suite for GET /api/restocking/recommendations."""

    def test_recommendations_structure(self, client):
        response = client.get("/api/restocking/recommendations?budget=10000")
        assert response.status_code == 200

        data = response.json()
        for key in ("budget", "items", "total_cost", "remaining_budget", "lead_time_days"):
            assert key in data
        assert data["budget"] == 10000
        assert len(data["items"]) > 0

        item = data["items"][0]
        for key in ("sku", "name", "trend", "quantity", "unit_cost", "line_total", "lead_time_days"):
            assert key in item

    @pytest.mark.parametrize("budget", [0, 50, 500, 1234.56, 5000, 10000, 50000])
    def test_total_never_exceeds_budget(self, client, budget):
        data = client.get(f"/api/restocking/recommendations?budget={budget}").json()
        assert data["total_cost"] <= budget
        assert data["total_cost"] + data["remaining_budget"] == pytest.approx(budget)
        assert sum(i["line_total"] for i in data["items"]) == pytest.approx(data["total_cost"])

    def test_line_totals_and_quantities_are_consistent(self, client):
        data = client.get("/api/restocking/recommendations?budget=50000").json()
        for item in data["items"]:
            assert item["quantity"] > 0
            assert item["quantity"] <= _gap(item)
            assert item["line_total"] == pytest.approx(item["quantity"] * item["unit_cost"])

    def test_items_ordered_by_priority(self, client):
        items = client.get("/api/restocking/recommendations?budget=50000").json()["items"]
        keys = [(TREND_ORDER[i["trend"]], -_gap(i)) for i in items]
        assert keys == sorted(keys)

    def test_only_positive_demand_gaps_recommended(self, client):
        items = client.get("/api/restocking/recommendations?budget=50000").json()["items"]
        assert all(_gap(i) > 0 for i in items)
        assert all(i["trend"] != "decreasing" for i in items)

    def test_zero_budget_returns_no_items(self, client):
        data = client.get("/api/restocking/recommendations?budget=0").json()
        assert data["items"] == []
        assert data["total_cost"] == 0
        assert data["lead_time_days"] == 0

    def test_large_budget_funds_every_gap(self, client):
        forecasts = client.get("/api/demand").json()
        expected = {f["item_sku"]: _gap(f) for f in forecasts if _gap(f) > 0}

        items = client.get("/api/restocking/recommendations?budget=1000000").json()["items"]
        assert {i["sku"]: i["quantity"] for i in items} == expected

    def test_small_budget_partially_funds_top_item(self, client):
        data = client.get("/api/restocking/recommendations?budget=100").json()
        top = data["items"][0]
        assert top["trend"] == "increasing"
        assert top["quantity"] < _gap(top)

    def test_lead_time_is_max_of_items(self, client):
        data = client.get("/api/restocking/recommendations?budget=50000").json()
        assert data["lead_time_days"] == max(i["lead_time_days"] for i in data["items"])

    def test_negative_budget_rejected(self, client):
        response = client.get("/api/restocking/recommendations?budget=-1")
        assert response.status_code == 422

    def test_missing_budget_rejected(self, client):
        response = client.get("/api/restocking/recommendations")
        assert response.status_code == 422

    @pytest.mark.parametrize("budget", ["10000001", "1e308", "inf"])
    def test_budget_above_limit_rejected(self, client, budget):
        response = client.get(f"/api/restocking/recommendations?budget={budget}")
        assert response.status_code == 422


def _forecast(sku, trend, current, forecasted, unit_cost, lead_time_days=7):
    return {
        "item_sku": sku, "item_name": sku, "trend": trend,
        "current_demand": current, "forecasted_demand": forecasted,
        "unit_cost": unit_cost, "lead_time_days": lead_time_days,
    }


class TestBuildRestockPlan:
    """Unit tests for the greedy allocation helper using synthetic forecasts."""

    def test_trend_tiers_including_decreasing_with_positive_gap(self):
        forecasts = [
            _forecast("DEC-1", "decreasing", 10, 20, 1.0),
            _forecast("STB-1", "stable", 10, 15, 1.0),
            _forecast("INC-1", "increasing", 10, 12, 1.0),
        ]
        plan = main.build_restock_plan(forecasts, 1000)
        assert [i["sku"] for i in plan["items"]] == ["INC-1", "STB-1", "DEC-1"]

    def test_equal_gaps_tie_break_on_sku(self):
        forecasts = [
            _forecast("ZZZ-1", "increasing", 0, 10, 1.0),
            _forecast("AAA-1", "increasing", 0, 10, 1.0),
        ]
        plan = main.build_restock_plan(forecasts, 1000)
        assert [i["sku"] for i in plan["items"]] == ["AAA-1", "ZZZ-1"]

    def test_leftover_budget_carries_to_cheaper_item(self):
        forecasts = [
            _forecast("BIG-1", "increasing", 0, 10, 30.0, lead_time_days=20),
            _forecast("SML-1", "stable", 0, 10, 4.0, lead_time_days=3),
        ]
        # 100 buys 3 x 30 = 90, leaving 10 which buys 2 x 4 = 8
        plan = main.build_restock_plan(forecasts, 100)
        assert [(i["sku"], i["quantity"]) for i in plan["items"]] == [("BIG-1", 3), ("SML-1", 2)]
        assert plan["total_cost"] == 98
        assert plan["remaining_budget"] == 2
        assert plan["lead_time_days"] == 20

    def test_sub_cent_budget_reconciles(self):
        plan = main.build_restock_plan([_forecast("A-1", "increasing", 0, 5, 3.33)], 10.005)
        assert plan["total_cost"] + plan["remaining_budget"] == pytest.approx(plan["budget"])


class TestRestockOrders:
    """Test suite for POST/GET /api/restocking/orders."""

    def test_no_submitted_orders_initially(self, client):
        response = client.get("/api/restocking/orders")
        assert response.status_code == 200
        assert response.json() == []

    def test_place_order(self, client):
        response = client.post("/api/restocking/orders", json={"budget": 5000})
        assert response.status_code == 201

        order = response.json()
        plan = client.get("/api/restocking/recommendations?budget=5000").json()
        assert order["status"] == "Submitted"
        assert order["budget"] == 5000
        assert order["total_cost"] == plan["total_cost"]
        assert order["items"] == plan["items"]
        assert order["lead_time_days"] == plan["lead_time_days"]
        submitted_year = datetime.fromisoformat(order["submitted_date"]).year
        assert order["order_number"] == f"RST-{submitted_year}-0001"

    def test_expected_delivery_matches_lead_time(self, client):
        order = client.post("/api/restocking/orders", json={"budget": 5000}).json()
        submitted = datetime.fromisoformat(order["submitted_date"])
        expected = datetime.fromisoformat(order["expected_delivery"])
        assert expected - submitted == timedelta(days=order["lead_time_days"])

    def test_submitted_orders_listed_newest_first(self, client):
        first = client.post("/api/restocking/orders", json={"budget": 1000}).json()
        second = client.post("/api/restocking/orders", json={"budget": 2000}).json()

        orders = client.get("/api/restocking/orders").json()
        assert [o["id"] for o in orders] == [second["id"], first["id"]]
        assert second["order_number"].endswith("-0002")

    def test_budget_too_small_returns_400(self, client):
        response = client.post("/api/restocking/orders", json={"budget": 1})
        assert response.status_code == 400
        assert "detail" in response.json()
        assert client.get("/api/restocking/orders").json() == []

    @pytest.mark.parametrize("payload", [{"budget": 0}, {"budget": -100}, {"budget": 10_000_001}, {}])
    def test_invalid_budget_rejected(self, client, payload):
        response = client.post("/api/restocking/orders", json=payload)
        assert response.status_code == 422
