"""
Tests for reports API endpoints.

Both report endpoints aggregate /api/orders, so each filtered report is
cross-checked against the same filters applied to /api/orders.
"""
import pytest

REPORT_FILTER_CASES = [
    "",
    "warehouse=Tokyo",
    "category=Sensors",
    "status=Delivered",
    "month=2025-03",
    "month=Q2-2025",
    "warehouse=San Francisco&category=Power Supplies&status=Delivered",
]


class TestQuarterlyReportsEndpoints:
    """Test suite for /api/reports/quarterly."""

    def test_get_quarterly_reports(self, client):
        """Test getting quarterly reports without filters."""
        response = client.get("/api/reports/quarterly")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0

        for quarter in data:
            for field in ["quarter", "total_orders", "total_revenue", "delivered_orders",
                          "avg_order_value", "fulfillment_rate"]:
                assert field in quarter
            assert quarter["total_orders"] > 0
            assert 0 <= quarter["fulfillment_rate"] <= 100

    def test_quarterly_reports_sorted(self, client):
        """Test that quarters are returned in chronological order."""
        data = client.get("/api/reports/quarterly").json()
        quarters = [q["quarter"] for q in data]
        assert quarters == sorted(quarters)

    def test_quarterly_revenue_is_rounded(self, client):
        """Test that revenue values carry no float summation noise."""
        data = client.get("/api/reports/quarterly").json()
        for quarter in data:
            assert quarter["total_revenue"] == round(quarter["total_revenue"], 2)

    @pytest.mark.parametrize("query", REPORT_FILTER_CASES)
    def test_quarterly_reports_match_filtered_orders(self, client, query):
        """Test that quarterly totals match /api/orders under the same filters."""
        orders = client.get(f"/api/orders?{query}").json()
        data = client.get(f"/api/reports/quarterly?{query}").json()

        assert sum(q["total_orders"] for q in data) == len(orders)
        assert abs(sum(q["total_revenue"] for q in data) - sum(o["total_value"] for o in orders)) < 0.05
        delivered = sum(1 for o in orders if o["status"] == "Delivered")
        assert sum(q["delivered_orders"] for q in data) == delivered

    def test_quarterly_reports_single_month_filter(self, client):
        """Test that a single-month filter yields only that month's quarter."""
        data = client.get("/api/reports/quarterly?month=2025-05").json()
        assert [q["quarter"] for q in data] == ["Q2-2025"]

    def test_quarterly_reports_no_matching_orders(self, client):
        """Test that filters matching nothing return an empty list."""
        response = client.get("/api/reports/quarterly?warehouse=Nowhere")
        assert response.status_code == 200
        assert response.json() == []


class TestMonthlyTrendsEndpoints:
    """Test suite for /api/reports/monthly-trends."""

    def test_get_monthly_trends(self, client):
        """Test getting monthly trends without filters."""
        response = client.get("/api/reports/monthly-trends")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0

        months = [m["month"] for m in data]
        assert months == sorted(months)
        for month in data:
            assert len(month["month"]) == 7  # YYYY-MM
            assert month["order_count"] > 0
            assert month["revenue"] == round(month["revenue"], 2)

    @pytest.mark.parametrize("query", REPORT_FILTER_CASES)
    def test_monthly_trends_match_filtered_orders(self, client, query):
        """Test that monthly totals match /api/orders under the same filters."""
        orders = client.get(f"/api/orders?{query}").json()
        data = client.get(f"/api/reports/monthly-trends?{query}").json()

        assert sum(m["order_count"] for m in data) == len(orders)
        assert abs(sum(m["revenue"] for m in data) - sum(o["total_value"] for o in orders)) < 0.05

    def test_monthly_trends_month_filter(self, client):
        """Test that a month filter returns only that month."""
        data = client.get("/api/reports/monthly-trends?month=2025-03").json()
        assert [m["month"] for m in data] == ["2025-03"]

    def test_monthly_trends_quarter_filter(self, client):
        """Test that a quarter filter returns that quarter's three months."""
        data = client.get("/api/reports/monthly-trends?month=Q3-2025").json()
        assert [m["month"] for m in data] == ["2025-07", "2025-08", "2025-09"]
