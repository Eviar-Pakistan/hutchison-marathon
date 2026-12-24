from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Registration


class WelcomePackApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        User = get_user_model()
        User.objects.create_user(
            username="admin",
            password="WalkathonAdmin2026",
            is_staff=True,
        )
        self.registration = Registration.objects.create(
            full_name="Sara Ali",
            contact_number="03007654321",
            email="sara@example.com",
            cnic="3520212345672",
            unique_code="12345",
        )

    def test_welcome_pack_sets_both_flags(self):
        login = self.client.post(
            "/api/admin/login/",
            {"username": "admin", "password": "WalkathonAdmin2026"},
            format="json",
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        response = self.client.post(
            f"/api/admin/registrations/{self.registration.id}/welcome-pack/"
        )
        self.assertEqual(response.status_code, 200)
        self.registration.refresh_from_db()
        self.assertTrue(self.registration.welcome_pack)
        self.assertTrue(self.registration.participate)
