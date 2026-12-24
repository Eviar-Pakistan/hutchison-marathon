from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Registration
from .validators import validate_cnic, validate_contact_number, validate_full_name


class ValidatorTests(TestCase):
    def test_local_and_country_code_numbers(self):
        self.assertEqual(validate_contact_number("03001234567"), "03001234567")
        self.assertEqual(validate_contact_number("+92 300 1234567"), "03001234567")
        self.assertEqual(validate_contact_number("923001234567"), "03001234567")

    def test_cnic_accepts_dashes(self):
        self.assertEqual(validate_cnic("35202-1234567-1"), "3520212345671")

    def test_name_rejects_digits(self):
        with self.assertRaises(ValueError):
            validate_full_name("Ali 123")


class RegistrationApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        User = get_user_model()
        self.admin = User.objects.create_user(
            username="admin",
            password="WalkathonAdmin2026",
            is_staff=True,
        )

    def test_register_and_admin_actions(self):
        response = self.client.post(
            "/api/register/",
            {
                "full_name": "Ahmed Khan",
                "contact_number": "+923001234567",
                "email": "ahmed@example.com",
                "cnic": "35202-1234567-1",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        registration = Registration.objects.get(email="ahmed@example.com")
        self.assertEqual(registration.contact_number, "03001234567")
        self.assertEqual(registration.cnic, "3520212345671")
        self.assertRegex(registration.unique_code, r"^\d{5}$")
        self.assertFalse(registration.welcome_pack)
        self.assertFalse(registration.participate)

        login = self.client.post(
            "/api/admin/login/",
            {"username": "admin", "password": "WalkathonAdmin2026"},
            format="json",
        )
        self.assertEqual(login.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")

        lookup = self.client.get(f"/api/admin/lookup/?code={registration.unique_code}")
        self.assertEqual(lookup.status_code, 200)
        self.assertEqual(lookup.data["full_name"], "Ahmed Khan")

        proceed = self.client.post(f"/api/admin/registrations/{registration.id}/proceed/")
        self.assertEqual(proceed.status_code, 200)
        registration.refresh_from_db()
        self.assertTrue(registration.participate)
        self.assertFalse(registration.welcome_pack)
