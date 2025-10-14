from django.urls import reverse
from django.contrib.auth import get_user_model
from django.test import tag
from rest_framework.test import APITestCase
from rest_framework import status

from cms.models import ProductCategory, Product, Cart, Message


@tag('cart', 'communication', 'contract')
class CartCommunicationContractTests(APITestCase):
    """验证 Cart ↔ Communication 领域契约是否符合预期。

    场景覆盖：
    1. 登录用户同步本地购物车至服务器；
    2. 基于购物车生成询价留言内容并提交成功；
    3. 购物车记录保持唯一性，留言内容包含购物车产品详情。
    """

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="contract-user",
            email="contract-user@example.com",
            password="testpass123",
        )
        self.client.force_authenticate(self.user)

        self.category = ProductCategory.objects.create(
            name_zh="工业阀门",
            name_en="Industrial Valve",
            slug="industrial-valve",
        )
        self.product = Product.objects.create(
            name_zh="高压球阀",
            name_en="High Pressure Ball Valve",
            slug="high-pressure-ball-valve",
            category=self.category,
            price=1999.00,
        )

    def test_cart_sync_and_message_submission_contract(self):
        sync_url = reverse("cart-sync-from-local")
        cart_payload = {
            "items": [
                {
                    "product": {"id": self.product.id},
                    "quantity": 3,
                    "notes": "急需报价",
                }
            ]
        }

        sync_response = self.client.post(sync_url, cart_payload, format="json")
        self.assertEqual(sync_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(len(sync_response.data), 1)

        cart_item = Cart.objects.get(user=self.user, product=self.product)
        self.assertEqual(cart_item.quantity, 3)
        self.assertEqual(cart_item.notes, "急需报价")

        message_url = reverse("message-list")
        message_content = (
            "尊敬的销售团队:\n\n"
            "请基于采购清单提供报价：\n"
            f"- 产品: {self.product.name_zh}\n"
            f"- 数量: {cart_item.quantity}\n"
            f"- 备注: {cart_item.notes}\n"
        )
        message_payload = {
            "name": "测试采购用户",
            "email": "buyer@example.com",
            "content": message_content,
        }

        message_response = self.client.post(message_url, message_payload, format="json")
        self.assertEqual(message_response.status_code, status.HTTP_201_CREATED)

        created_message = Message.objects.latest("created_at")
        self.assertIn(self.product.name_zh, created_message.content)
        self.assertIn("数量: 3", created_message.content)
        self.assertEqual(created_message.user, self.user)

        # 再次同步确保唯一约束仍生效
        second_sync_response = self.client.post(sync_url, cart_payload, format="json")
        self.assertEqual(second_sync_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Cart.objects.filter(user=self.user, product=self.product).count(), 1)
