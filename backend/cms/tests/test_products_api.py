from django.urls import reverse
from django.test import tag
from rest_framework import status
from rest_framework.test import APITestCase

from cms.models import Product, ProductCategory


@tag("catalog", "api")
class ProductAPITests(APITestCase):
    def setUp(self):
        self.top_category = ProductCategory.objects.create(
            name_zh="阀门",
            name_en="Valves",
            slug="valves",
            order=1,
            is_active=True,
        )
        self.sub_category = ProductCategory.objects.create(
            name_zh="球阀",
            name_en="Ball Valves",
            slug="ball-valves",
            parent=self.top_category,
            order=2,
            is_active=True,
        )
        self.product = Product.objects.create(
            name_zh="高压球阀",
            name_en="High Pressure Ball Valve",
            slug="hp-ball-valve",
            is_active=True,
            category=self.sub_category,
        )

    def test_list_products(self):
        url = reverse("product-list")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.data if isinstance(resp.data, list) else resp.data.get("results", [])
        slugs = [item.get("slug") for item in data]
        self.assertIn(self.product.slug, slugs)

    def test_retrieve_product_by_slug(self):
        url = reverse("product-detail", kwargs={"slug": self.product.slug})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data.get("slug"), self.product.slug)

    def test_category_list_default_top_level(self):
        url = reverse("productcategory-list")
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        data = resp.data if isinstance(resp.data, list) else resp.data.get("results", [])
        # 仅返回顶级分类
        slugs = [item.get("slug") for item in data]
        self.assertIn(self.top_category.slug, slugs)
        self.assertNotIn(self.sub_category.slug, slugs)
