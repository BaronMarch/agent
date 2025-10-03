from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'role', 'is_active', 'date_joined']
    list_filter = ['role', 'is_active', 'is_staff', 'date_joined']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    
    fieldsets = UserAdmin.fieldsets + (
        (_("额外信息"), {
            'fields': ('role', 'phone', 'company', 'avatar', 'email_verified')
        }),
    )
    
    add_fieldsets = UserAdmin.add_fieldsets + (
        (_("额外信息"), {
            'fields': ('role', 'phone', 'company', 'avatar', 'email_verified')
        }),
    )
