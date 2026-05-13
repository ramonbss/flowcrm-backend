import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from apps.contacts.models import Contact
from apps.orders.models import Order


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def make_contact():
    def _make(first_name="Test", last_name="User", email=None):
        email = email or f"{first_name.lower()}.{last_name.lower()}@example.com"
        return Contact.objects.create(
            first_name=first_name, last_name=last_name, email=email
        )

    return _make


@pytest.mark.django_db
class TestSalesReport:
    def test_empty_report(self, api_client):
        """Returns 200 with an empty list when there are no orders."""
        url = reverse("sales-report")
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data == []

    def test_report_response_keys(self, api_client, make_contact):
        """Response items contain exactly contact_name and total_revenue."""
        contact = make_contact("Alice", "Smith")
        Order.objects.create(contact=contact, total_amount=100.00)

        url = reverse("sales-report")
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        record = response.data[0]
        assert "contact_name" in record
        assert "total_revenue" in record

    def test_report_aggregates_correctly(self, api_client, make_contact):
        """Multiple orders for the same contact are summed into one row."""
        alice = make_contact("Alice", "Smith", email="alice@example.com")
        bob = make_contact("Bob", "Jones", email="bob@example.com")

        Order.objects.create(contact=alice, total_amount=600.00)
        Order.objects.create(contact=alice, total_amount=400.00)  # alice total = 1000
        Order.objects.create(contact=bob, total_amount=300.00)    # bob total   = 300

        url = reverse("sales-report")
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2

        # Should be sorted descending by revenue
        assert response.data[0]["contact_name"] == "Alice Smith"
        assert float(response.data[0]["total_revenue"]) == pytest.approx(1000.00)

        assert response.data[1]["contact_name"] == "Bob Jones"
        assert float(response.data[1]["total_revenue"]) == pytest.approx(300.00)

    def test_report_sorted_descending(self, api_client, make_contact):
        """Lower-revenue contact must appear after higher-revenue contact."""
        low = make_contact("Low", "Rev", email="low@example.com")
        high = make_contact("High", "Rev", email="high@example.com")

        Order.objects.create(contact=low, total_amount=50.00)
        Order.objects.create(contact=high, total_amount=9999.00)

        url = reverse("sales-report")
        response = api_client.get(url)

        revenues = [r["total_revenue"] for r in response.data]
        assert revenues == sorted(revenues, reverse=True)


@pytest.mark.django_db
class TestMonthlyRevenueReport:
    def test_empty_report(self, api_client):
        """Returns 200 with an empty list when there are no orders."""
        url = reverse("monthly-revenue-report")
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data == []

    def test_report_response_keys(self, api_client, make_contact):
        """Response items contain exactly 'month' and 'total_revenue'."""
        contact = make_contact("Alice", "Smith")
        Order.objects.create(contact=contact, total_amount=500.00)

        url = reverse("monthly-revenue-report")
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        record = response.data[0]
        assert "month" in record
        assert "total_revenue" in record

    def test_month_format(self, api_client, make_contact):
        """'month' field must be formatted as YYYY-MM."""
        contact = make_contact("Bob", "Jones")
        Order.objects.create(contact=contact, total_amount=100.00)

        url = reverse("monthly-revenue-report")
        response = api_client.get(url)

        month_value = response.data[0]["month"]
        # Expect e.g. "2025-01" — exactly 7 chars with a dash at position 4
        assert len(month_value) == 7
        assert month_value[4] == "-"

    def test_aggregates_multiple_orders_same_month(self, api_client, make_contact):
        """Multiple orders in the same month are summed into a single row."""
        contact = make_contact("Carol", "White")
        Order.objects.create(contact=contact, total_amount=200.00)
        Order.objects.create(contact=contact, total_amount=300.00)

        url = reverse("monthly-revenue-report")
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        # Both orders land in the same month → one row
        assert len(response.data) == 1
        assert float(response.data[0]["total_revenue"]) == pytest.approx(500.00)

    def test_sorted_chronologically(self, api_client, make_contact, db):
        """Rows must be ordered oldest month first."""
        from django.utils import timezone
        from datetime import timedelta

        contact = make_contact("Dan", "Black")

        # Create two orders and backdate one via update() to bypass auto_now_add
        o1 = Order.objects.create(contact=contact, total_amount=100.00)
        o2 = Order.objects.create(contact=contact, total_amount=200.00)

        # Shift o1 back ~40 days so it falls in a different (earlier) month
        older_date = timezone.now() - timedelta(days=40)
        Order.objects.filter(pk=o1.pk).update(created_at=older_date)

        url = reverse("monthly-revenue-report")
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        months = [r["month"] for r in response.data]
        assert months == sorted(months), "Months should be in ascending chronological order"

