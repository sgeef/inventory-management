"""
Tests for dashboard API endpoints.
"""
import pytest


class TestDashboardEndpoints:
    """Test suite for dashboard-related endpoints."""

    def test_get_dashboard_summary(self, client):
        """Test getting dashboard summary."""
        response = client.get("/api/dashboard/summary")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, dict)

        # Check required fields
        required_fields = [
            "total_inventory_value",
            "low_stock_items",
            "pending_orders",
            "total_backlog_items",
            "total_orders_value"
        ]

        for field in required_fields:
            assert field in data, f"Missing field: {field}"

    def test_dashboard_summary_data_types(self, client):
        """Test that dashboard summary has correct data types."""
        response = client.get("/api/dashboard/summary")
        data = response.json()

        assert isinstance(data["total_inventory_value"], (int, float))
        assert isinstance(data["low_stock_items"], int)
        assert isinstance(data["pending_orders"], int)
        assert isinstance(data["total_backlog_items"], int)
        assert isinstance(data["total_orders_value"], (int, float))

    def test_dashboard_summary_non_negative_values(self, client):
        """Test that dashboard summary values are non-negative."""
        response = client.get("/api/dashboard/summary")
        data = response.json()

        assert data["total_inventory_value"] >= 0
        assert data["low_stock_items"] >= 0
        assert data["pending_orders"] >= 0
        assert data["total_backlog_items"] >= 0
        assert data["total_orders_value"] >= 0

    def test_dashboard_summary_with_warehouse_filter(self, client):
        """Test dashboard summary with warehouse filter."""
        response = client.get("/api/dashboard/summary?warehouse=San Francisco")
        assert response.status_code == 200

        data = response.json()
        assert "total_inventory_value" in data
        assert "total_orders_value" in data

    def test_dashboard_summary_with_category_filter(self, client):
        """Test dashboard summary with category filter."""
        response = client.get("/api/dashboard/summary?category=Sensors")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, dict)

    def test_dashboard_summary_with_status_filter(self, client):
        """Test dashboard summary with status filter."""
        response = client.get("/api/dashboard/summary?status=Processing")
        assert response.status_code == 200

        data = response.json()
        # Pending orders should reflect the filter
        assert "pending_orders" in data

    def test_dashboard_summary_with_month_filter(self, client):
        """Test dashboard summary with month filter."""
        response = client.get("/api/dashboard/summary?month=2025-01")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, dict)

    def test_dashboard_summary_with_multiple_filters(self, client):
        """Test dashboard summary with multiple filters."""
        response = client.get(
            "/api/dashboard/summary?warehouse=London&category=Sensors&status=Delivered&month=2025-01"
        )
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, dict)
        # All required fields should still be present
        assert "total_inventory_value" in data
        assert "total_orders_value" in data

    def test_dashboard_summary_with_all_filters(self, client):
        """Test that 'all' filter values work correctly."""
        response = client.get(
            "/api/dashboard/summary?warehouse=all&category=all&status=all&month=all"
        )
        assert response.status_code == 200

        # Should return same as no filters
        response_no_filter = client.get("/api/dashboard/summary")
        assert response.json() == response_no_filter.json()

    def test_dashboard_summary_power_supplies_filter(self, client):
        """Test dashboard summary with Power Supplies category filter."""
        response = client.get("/api/dashboard/summary?category=Power Supplies")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, dict)
        # Should have inventory value for Power Supplies items
        assert data["total_inventory_value"] >= 0

    def test_dashboard_pending_orders_calculation(self, client):
        """Test that pending orders are calculated correctly."""
        # Get all orders
        orders_response = client.get("/api/orders")
        all_orders = orders_response.json()

        # Count processing and backordered orders
        pending_count = sum(
            1 for order in all_orders
            if order["status"].lower() in ["processing", "backordered"]
        )

        # Get dashboard summary
        dashboard_response = client.get("/api/dashboard/summary")
        dashboard_data = dashboard_response.json()

        assert dashboard_data["pending_orders"] == pending_count

    def test_dashboard_low_stock_items_calculation(self, client):
        """Test that low stock items are calculated correctly."""
        # Get all inventory
        inventory_response = client.get("/api/inventory")
        all_inventory = inventory_response.json()

        # Count items at or below reorder point
        low_stock_count = sum(
            1 for item in all_inventory
            if item["quantity_on_hand"] <= item["reorder_point"]
        )

        # Get dashboard summary
        dashboard_response = client.get("/api/dashboard/summary")
        dashboard_data = dashboard_response.json()

        assert dashboard_data["low_stock_items"] == low_stock_count

    def test_dashboard_inventory_value_calculation(self, client):
        """Test that total inventory value is calculated correctly."""
        # Get all inventory
        inventory_response = client.get("/api/inventory")
        all_inventory = inventory_response.json()

        # Calculate total value
        expected_value = sum(
            item["quantity_on_hand"] * item["unit_cost"]
            for item in all_inventory
        )

        # Get dashboard summary
        dashboard_response = client.get("/api/dashboard/summary")
        dashboard_data = dashboard_response.json()

        # Allow small floating point differences
        assert abs(dashboard_data["total_inventory_value"] - expected_value) < 0.01


class TestDashboardSummaryAggregates:
    """Additive order aggregates returned by /api/dashboard/summary."""

    def test_aggregate_fields_present(self, client):
        data = client.get("/api/dashboard/summary").json()
        for field in [
            "order_count", "avg_order_value", "status_counts", "orders_by_month",
            "on_time_rate", "avg_fulfillment_days", "inventory_by_category", "top_products",
        ]:
            assert field in data, f"Missing field: {field}"
        assert len(data["orders_by_month"]) == 12
        assert set(data["status_counts"]) == {"delivered", "shipped", "processing", "backordered"}

    def test_aggregates_match_orders_endpoint(self, client):
        params = "?warehouse=Tokyo&status=Delivered"
        summary = client.get(f"/api/dashboard/summary{params}").json()
        orders = client.get(f"/api/orders{params}").json()
        assert summary["order_count"] == len(orders)
        assert sum(summary["status_counts"].values()) == len(orders)
        assert sum(summary["orders_by_month"]) == len(orders)
        assert summary["total_orders_value"] == pytest.approx(sum(o["total_value"] for o in orders))

    def test_top_products_shape_and_limit(self, client):
        products = client.get("/api/dashboard/summary").json()["top_products"]
        assert 0 < len(products) <= 12
        for p in products:
            for field in ["name", "sku", "category", "warehouse", "units_ordered",
                          "revenue", "stock_level", "quantity_on_hand", "reorder_point",
                          "first_order_date"]:
                assert field in p
        skus = [p["sku"] for p in products]
        assert len(skus) == len(set(skus))

    def test_top_products_include_stock_numbers(self, client):
        """Product details modal needs current stock and reorder point."""
        products = client.get("/api/dashboard/summary").json()["top_products"]
        known = [p for p in products if p["stock_level"] != "Unknown"]
        assert known
        assert all(isinstance(p["quantity_on_hand"], int) for p in known)
        assert all(isinstance(p["reorder_point"], int) for p in known)

    def test_empty_result_aggregates(self, client):
        data = client.get("/api/dashboard/summary?month=1999-01").json()
        assert data["order_count"] == 0
        assert data["avg_order_value"] == 0
        assert data["top_products"] == []
        assert data["inventory_by_category"] == []
        assert data["orders_by_month"] == [0] * 12

    def test_inventory_by_category_total(self, client):
        data = client.get("/api/dashboard/summary").json()
        total = sum(c["value"] for c in data["inventory_by_category"])
        assert total == pytest.approx(data["total_inventory_value"], abs=0.5)

    def test_revenue_by_month_matches_total(self, client):
        data = client.get("/api/dashboard/summary").json()
        assert len(data["revenue_by_month"]) == 12
        assert sum(data["revenue_by_month"]) == pytest.approx(data["total_orders_value"], abs=0.5)
