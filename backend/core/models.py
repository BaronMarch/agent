from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _
from django.utils import timezone

class User(AbstractUser):
    """自定义用户模型"""
    ROLE_CHOICES = [
        ('superadmin', _("超级管理员")),
        ('editor', _("内容编辑员")),
        ('customer', _("客户")),
    ]
    
    role = models.CharField(_("角色"), max_length=20, choices=ROLE_CHOICES, default='customer')
    phone = models.CharField(_("电话"), max_length=20, blank=True)
    company = models.CharField(_("公司"), max_length=200, blank=True)
    avatar = models.ImageField(_("头像"), upload_to='avatars/', null=True, blank=True)
    email_verified = models.BooleanField(_("邮箱已验证"), default=False)
    username_last_modified = models.DateTimeField(_("上次修改登录名时间"), null=True, blank=True)
    
    class Meta:
        verbose_name = _("用户")
        verbose_name_plural = _("用户")
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    def is_admin(self):
        return self.role in ['superadmin', 'editor']
    
    def can_modify_username(self):
        """检查是否可以修改用户名（一年只能修改一次）"""
        if not self.username_last_modified:
            return True
        # 检查距离上次修改是否超过一年
        one_year_ago = timezone.now() - timezone.timedelta(days=365)
        return self.username_last_modified < one_year_ago
    
    def get_next_username_modification_date(self):
        """获取下次可以修改用户名的日期"""
        if not self.username_last_modified:
            return None
        return self.username_last_modified + timezone.timedelta(days=365)
