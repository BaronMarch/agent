from django.urls import reverse
from django.test import tag
from rest_framework.test import APITestCase
from rest_framework import status


@tag("media", "api")
class MediaAPITests(APITestCase):
    def test_media_list_empty_ok(self):
        url = reverse("media-list")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)

    def test_media_file_types(self):
        url = reverse("media-file-types")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        # 兼容非分页列表与分页结果（包含 results 字段）
        data = resp.data if isinstance(resp.data, list) else resp.data.get("results", [])
        self.assertIsInstance(data, list)

    def test_check_duplicate_without_param(self):
        url = reverse("media-check-duplicate")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_check_duplicate_with_param(self):
        url = reverse("media-check-duplicate") + "?filename=not_exists.jpg"
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertIn("exists", resp.data)
        self.assertFalse(resp.data["exists"]) 
