import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from apps.contacts.models import Contact
from apps.orders.models import Order, LineItem


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def create_contact():
    def make_contact(email="order-tester@example.com"):
        return Contact.objects.create(
            first_name="Order", last_name="Tester", email=email
        )

    return make_contact


@pytest.fixture
def create_order(create_contact):
    def make_order(contact=None):
        if not contact:
            contact = create_contact()
        return Order.objects.create(contact=contact, total_amount=100.00)

    return make_order


@pytest.mark.django_db
class TestOrderModel:
    def test_create_order(self, create_contact):
        contact = create_contact()
        order = Order.objects.create(contact=contact, total_amount=10.00)
        assert order.public_id is not None
        assert "Order #" in str(order)

    def test_create_line_item(self, create_order):
        order = create_order()
        item = LineItem.objects.create(
            order=order, description="Test Item", quantity=2, unit_price=10.00
        )
        assert item.public_id is not None
        assert "Test Item" in str(item)


@pytest.mark.django_db
class TestOrderAPI:
    def test_list_orders(self, api_client, create_order):
        order = create_order()
        # Add a line item to check nested serialization
        LineItem.objects.create(
            order=order, description="Test Item", quantity=1, unit_price=5.00
        )

        url = reverse("order-list")
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 1
        # Check nested relation
        assert len(response.data[0]["items"]) == 1
        assert response.data[0]["items"][0]["description"] == "Test Item"

    def test_create_order(self, api_client, create_contact):
        contact = create_contact()
        url = reverse("order-list")
        data = {
            "contact": contact.pk,  # Submitting PK of the exact contact
            "status": "DRAFT",
            "notes": "Test order API",
            "total_amount": "0.00",
        }
        response = api_client.post(url, data, format="json")

        assert response.status_code == status.HTTP_201_CREATED
        assert Order.objects.count() == 1
        assert response.data["contact"] == contact.pk

    def test_retrieve_order(self, api_client, create_order):
        order = create_order()
        url = reverse("order-detail", kwargs={"public_id": order.public_id})
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.data["status"] == "DRAFT"

    def test_update_order_status(self, api_client, create_order):
        order = create_order()
        url = reverse("order-detail", kwargs={"public_id": order.public_id})

        # Partially update just the status
        data = {"status": "PAID"}
        response = api_client.patch(url, data, format="json")

        assert response.status_code == status.HTTP_200_OK
        order.refresh_from_db()
        assert order.status == "PAID"

    def test_delete_order(self, api_client, create_order):
        order = create_order()
        url = reverse("order-detail", kwargs={"public_id": order.public_id})

        response = api_client.delete(url)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert Order.objects.count() == 0
