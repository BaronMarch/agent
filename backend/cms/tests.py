from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from .models import Message
from django.core.cache import cache

class MessageAPITestCase(APITestCase):
    
    def setUp(self):
        # 清除缓存
        cache.clear()
    
    def test_create_valid_message(self):
        """测试创建有效留言"""
        url = reverse('message-list')
        data = {
            'name': '测试用户',
            'email': 'test@example.com',
            'content': '这是一条有效的测试留言内容，长度足够通过验证。'
        }
        
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Message.objects.count(), 1)
        
        message = Message.objects.first()
        self.assertEqual(message.name, '测试用户')
        self.assertEqual(message.email, 'test@example.com')
        self.assertIsNotNone(message.ip_address)
    
    def test_message_validation_name_too_short(self):
        """测试姓名过短验证"""
        url = reverse('message-list')
        data = {
            'name': 'a',
            'email': 'test@example.com',
            'content': '这是一条测试留言内容。'
        }
        
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('name', response.data)
    
    def test_message_validation_invalid_email(self):
        """测试邮箱格式验证"""
        url = reverse('message-list')
        data = {
            'name': '测试用户',
            'email': 'invalid-email',
            'content': '这是一条测试留言内容。'
        }
        
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', response.data)
    
    def test_message_validation_content_too_short(self):
        """测试内容过短验证"""
        url = reverse('message-list')
        data = {
            'name': '测试用户',
            'email': 'test@example.com',
            'content': '短'
        }
        
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('content', response.data)
    
    def test_spam_content_detection(self):
        """测试垃圾内容检测"""
        url = reverse('message-list')
        data = {
            'name': '垃圾信息',
            'email': 'spam@example.com',
            'content': 'http://spam.com 优惠促销 www.discount.com 免费赚钱投资理财贷款信用卡保险代理加盟批发代购微商'
        }
        
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('content', response.data)
    
    def test_rate_limiting(self):
        """测试提交频率限制"""
        url = reverse('message-list')
        data = {
            'name': '测试用户',
            'email': 'test@example.com',
            'content': '这是一条测试留言内容。'
        }
        
        # 提交3次应该都成功
        for i in range(3):
            response = self.client.post(url, data, format='json')
            self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # 第4次应该被限制
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        # 频率限制错误直接返回错误消息，不包含特定字段
    
    def test_phone_validation(self):
        """测试电话格式验证"""
        url = reverse('message-list')
        data = {
            'name': '测试用户',
            'email': 'test@example.com',
            'phone': '1234567',  # 过短
            'content': '这是一条测试留言内容。'
        }
        
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('phone', response.data)
    
    def test_company_field_validation(self):
        """测试公司字段验证"""
        url = reverse('message-list')
        data = {
            'name': '测试用户',
            'email': 'test@example.com',
            'company': 'a' * 201,  # 超过200字符
            'content': '这是一条测试留言内容。'
        }
        
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('company', response.data)

class MessageModelTest(TestCase):
    
    def test_message_creation(self):
        """测试留言模型创建"""
        message = Message.objects.create(
            name='测试用户',
            email='test@example.com',
            content='这是一条测试留言内容。'
        )
        
        self.assertEqual(str(message), '测试用户 - test@example.com')
        self.assertEqual(message.status, 'pending')