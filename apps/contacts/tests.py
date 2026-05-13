import pytest
import uuid
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.db.utils import IntegrityError
from apps.contacts.models import Contact


@pytest.fixture
def api_client():
    """Provides a DRF API client for testing views."""
    return APIClient()


@pytest.fixture
def create_contact():
    """Factory fixture to create contact instances simply inside tests."""

    def make_contact(**kwargs):
        defaults = {
            "first_name": "Test",
            "last_name": "User",
            "email": f"test_{uuid.uuid4().hex[:6]}@example.com",
            "phone": "1234567890",
            "notes": "Test notes",
        }
        defaults.update(kwargs)
        return Contact.objects.create(**defaults)

    return make_contact


@pytest.mark.django_db
class TestContactModel:
    def test_create_contact_model(self, create_contact):
        contact = create_contact(first_name="Jane", last_name="Doe")
        assert contact.public_id is not None
        assert str(contact) == "Jane Doe"

    def test_contact_email_unique(self, create_contact):
        create_contact(email="unique@test.com")
        with pytest.raises(IntegrityError):
            create_contact(email="unique@test.com")


@pytest.mark.django_db
class TestContactAPI:
    def test_list_contacts(self, api_client, create_contact):
        create_contact()
        create_contact()

        url = reverse("contact-list")
        response = api_client.get(url)

        assert response.status_code == status.HTTP_200_OK
        # Since it's using the standard DRF response without pagination, it should be a list
        assert len(response.data) == 2

    def test_create_contact(self, api_client):
        url = reverse("contact-list")
        data = {
            "first_name": "Alice",
            "last_name": "Smith",
            "email": "alice@test.com",
            "phone": "555-1234",
        }
        response = api_client.post(url, data, format="json")

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["first_name"] == "Alice"
        assert Contact.objects.count() == 1

    def test_create_contact_invalid_email(self, api_client):
        url = reverse("contact-list")
        data = {"first_name": "Alice", "last_name": "Smith", "email": "not-an-email"}
        response = api_client.post(url, data, format="json")

        # Expecting a 400 Bad Request
        assert response.status_code == status.HTTP_400_BAD_REQUEST

        # Verify the global exception handler structured the response correctly
        assert response.data["status"] == "error"
        assert "email" in response.data["details"]

    def test_create_contact_missing_fields(self, api_client):
        url = reverse("contact-list")
        data = {"first_name": "OnlyFirstName"}  # Missing last_name and email
        response = api_client.post(url, data, format="json")

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "last_name" in response.data["details"]
        assert "email" in response.data["details"]

    def test_retrieve_contact(self, api_client, create_contact):
        contact = create_contact(email="retrieve@test.com")
        url = reverse("contact-detail", kwargs={"public_id": contact.public_id})

        response = api_client.get(url)
        assert response.status_code == status.HTTP_200_OK
        assert response.data["email"] == "retrieve@test.com"

    def test_retrieve_non_existent_contact(self, api_client):
        url = reverse("contact-detail", kwargs={"public_id": uuid.uuid4()})
        response = api_client.get(url)

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.data["status"] == "error"

    def test_update_contact_put(self, api_client, create_contact):
        contact = create_contact(first_name="Old", last_name="Name")
        url = reverse("contact-detail", kwargs={"public_id": contact.public_id})

        data = {
            "first_name": "New",
            "last_name": "Name",
            "email": contact.email,  # Put requires all required fields
        }
        response = api_client.put(url, data, format="json")

        assert response.status_code == status.HTTP_200_OK
        contact.refresh_from_db()
        assert contact.first_name == "New"

    def test_update_contact_patch(self, api_client, create_contact):
        contact = create_contact(first_name="Old")
        url = reverse("contact-detail", kwargs={"public_id": contact.public_id})

        data = {"first_name": "Patched"}
        response = api_client.patch(url, data, format="json")

        assert response.status_code == status.HTTP_200_OK
        contact.refresh_from_db()
        assert contact.first_name == "Patched"

    def test_delete_contact(self, api_client, create_contact):
        contact = create_contact()
        url = reverse("contact-detail", kwargs={"public_id": contact.public_id})

        response = api_client.delete(url)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert Contact.objects.count() == 0
