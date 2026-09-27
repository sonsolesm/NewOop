from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class RegistrationTests(APITestCase):
    def test_register_creates_user_and_returns_token(self):
        url = reverse("register")
        payload = {
            "username": "sonsoles",
            "email": "sonsoles@example.com",
            "password": "SuperSecret123",
            "password_confirm": "SuperSecret123",
        }
        response = self.client.post(url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("token", response.data)
        self.assertTrue(User.objects.filter(username="sonsoles").exists())

    def test_register_rejects_password_mismatch(self):
        url = reverse("register")
        payload = {
            "username": "sonsoles",
            "password": "SuperSecret123",
            "password_confirm": "DoesNotMatch",
        }
        response = self.client.post(url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class LoginTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="sonsoles", password="SuperSecret123")

    def test_login_returns_token_for_valid_credentials(self):
        url = reverse("login")
        response = self.client.post(
            url, {"username": "sonsoles", "password": "SuperSecret123"}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("token", response.data)

    def test_login_rejects_invalid_credentials(self):
        url = reverse("login")
        response = self.client.post(
            url, {"username": "sonsoles", "password": "wrong"}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
