from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.test import tag

User = get_user_model()


@tag('identity', 'api')
class LoginAPITestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="test_login_user",
            email="test_login_user@example.com",
            password="StrongPass!234",
        )
        self.login_url = reverse("user-login")

    def test_login_success(self):
        payload = {
            "username": "test_login_user",
            "password": "StrongPass!234",
        }

        response = self.client.post(self.login_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("user", response.data)
        self.assertEqual(response.data["user"]["username"], "test_login_user")

    def test_login_failure_wrong_password(self):
        payload = {
            "username": "test_login_user",
            "password": "WrongPassword",
        }

        response = self.client.post(self.login_url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(response.data.get("error"), "密码错误")
