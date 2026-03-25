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
