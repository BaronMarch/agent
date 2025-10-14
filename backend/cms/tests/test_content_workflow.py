from django.contrib.auth import get_user_model
from django.test import TestCase, tag
from django.urls import reverse

from cms.models import ContentStatus, Page


@tag('content', 'workflow')
class ContentWorkflowTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.editor = User.objects.create_user(
            username='editor', password='pass', role='editor'
        )
        self.superadmin = User.objects.create_user(
            username='superadmin', password='pass', role='superadmin'
        )
        self.page = Page.objects.create(
            title_zh='测试页面',
            slug='test-page',
            status=ContentStatus.DRAFT,
        )

    def test_submit_for_review(self):
        self.client.force_login(self.editor)
        response = self.client.post(
            reverse('admin-page-submit', args=[self.page.pk]),
            {'notes': '提交审核'},
        )
        self.assertEqual(response.status_code, 200)
        self.page.refresh_from_db()
        self.assertEqual(self.page.status, ContentStatus.IN_REVIEW)
        self.assertEqual(self.page.submitted_by, self.editor)

    def test_approve(self):
        self.page.status = ContentStatus.IN_REVIEW
        self.page.save(update_fields=['status'])
        self.client.force_login(self.editor)
        response = self.client.post(
            reverse('admin-page-approve', args=[self.page.pk]),
            {'notes': '通过'},
        )
        self.assertEqual(response.status_code, 200)
        self.page.refresh_from_db()
        self.assertEqual(self.page.status, ContentStatus.APPROVED)
        self.assertEqual(self.page.approved_by, self.editor)

    def test_publish_requires_superadmin(self):
        self.page.status = ContentStatus.APPROVED
        self.page.save(update_fields=['status'])

        self.client.force_login(self.editor)
        response = self.client.post(
            reverse('admin-page-publish', args=[self.page.pk]),
            {'notes': '发布'},
        )
        self.assertEqual(response.status_code, 403)

        self.client.force_login(self.superadmin)
        response = self.client.post(
            reverse('admin-page-publish', args=[self.page.pk]),
            {'notes': '发布'},
        )
        self.assertEqual(response.status_code, 200)
        self.page.refresh_from_db()
        self.assertEqual(self.page.status, ContentStatus.PUBLISHED)
        self.assertTrue(self.page.is_published)
