from django.contrib import admin
from django.utils.html import format_html
from datetime import datetime, timedelta
from django.utils import timezone
from .models import Page, ProductCategory, Product, Message, About, HomeContent, ContactInfo

@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ['title_zh', 'slug', 'is_published', 'created_at', 'updated_at']
    list_filter = ['is_published', 'created_at']
    search_fields = ['slug', 'title_zh', 'title_en']
    prepopulated_fields = {'slug': ['title_zh']}
    readonly_fields = ['created_at', 'updated_at', 'keywords_preview']
    actions = ['generate_keywords_action']
    
    fieldsets = [
        ('基本信息', {
            'fields': ['title_zh', 'title_en', 'slug', 'is_published']
        }),
        ('内容编辑', {
            'fields': ['content_zh', 'content_en']
        }),
        ('SEO优化', {
            'fields': ['meta_description_zh', 'meta_description_en', 
                      'meta_keywords_zh', 'meta_keywords_en', 'keywords_preview']
        }),
        ('系统信息', {
            'fields': ['created_at', 'updated_at'],
            'classes': ['collapse']
        })
    ]
    
    def keywords_preview(self, obj):
        """显示关键词生成预览"""
        if obj.pk:  # 只有保存后的对象才能生成关键词
            generated_keywords = obj.generate_keywords_zh()
            return format_html(
                '<div style="background: #f8f9fa; padding: 10px; border-radius: 4px; margin: 10px 0;">'
                '<strong>自动生成的关键词预览:</strong><br>'
                '<span style="color: #666;">{}</span><br><br>'
                '<button type="button" onclick="document.getElementById(\'id_meta_keywords_zh\').value = \'{}\'" '
                'style="background: #28a745; color: white; border: none; padding: 5px 10px; border-radius: 3px; cursor: pointer;">'
                '应用到中文关键词'
                '</button>'
                '</div>',
                generated_keywords, generated_keywords
            )
        return "保存后可生成关键词预览"
    keywords_preview.short_description = '关键词生成工具'
    
    def generate_keywords_action(self, request, queryset):
        """批量生成关键词操作"""
        for page in queryset:
            if not page.meta_keywords_zh:  # 只有空的时候才生成
                page.meta_keywords_zh = page.generate_keywords_zh()
                page.save()
        self.message_user(request, f"已为 {queryset.count()} 个页面生成关键词")
    generate_keywords_action.short_description = "为选中页面生成关键词"

@admin.register(ProductCategory)
class ProductCategoryAdmin(admin.ModelAdmin):
    list_display = ['name_zh', 'slug', 'order', 'is_active']
    list_filter = ['is_active']
    search_fields = ['slug', 'name_zh', 'name_en']
    prepopulated_fields = {'slug': ['name_zh']}

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name_zh', 'category', 'price', 'is_featured', 'is_active', 'order', 'image_preview']
    list_filter = ['category', 'is_featured', 'is_active', 'created_at']
    search_fields = ['name_zh', 'name_en', 'description_zh', 'description_en']
    prepopulated_fields = {'slug': ['name_zh']}
    readonly_fields = ['created_at', 'updated_at', 'gallery_preview']
    actions = ['copy_products_action', 'activate_products_action', 'deactivate_products_action', 'feature_products_action', 'unfeature_products_action']
    
    fieldsets = [
        ('基本信息', {
            'fields': ['name_zh', 'name_en', 'slug', 'category', 'price', 'main_image']
        }),
        ('产品详情', {
            'fields': ['description_zh', 'description_en', 'description_de', 'description_ru',
                      'specifications_zh', 'specifications_en', 'specifications_de', 'specifications_ru']
        }),
        ('图片管理', {
            'fields': ['gallery_images', 'gallery_preview'],
            'classes': ['collapse']
        }),
        ('状态设置', {
            'fields': ['is_featured', 'is_active', 'order']
        }),
        ('系统信息', {
            'fields': ['created_at', 'updated_at'],
            'classes': ['collapse']
        })
    ]
    
    def image_preview(self, obj):
        if obj.main_image and obj.main_image.file:
            return format_html('<img src="{}" style="width: 50px; height: 50px; object-fit: cover;" />', obj.main_image.file.url)
        return "No Image"
    image_preview.short_description = 'Image Preview'
    
    def gallery_preview(self, obj):
        """显示图库图片预览"""
        if obj.pk and obj.gallery_images.exists():
            images_html = []
            for media in obj.gallery_images.all()[:6]:  # 最多显示6张图片
                if media.is_image() and media.file:
                    images_html.append(
                        f'<img src="{media.file.url}" style="width: 60px; height: 60px; '
                        f'object-fit: cover; margin: 2px; border-radius: 4px; border: 1px solid #ddd;" />'
                    )
            
            if images_html:
                return format_html(
                    '<div style="background: #f8f9fa; padding: 10px; border-radius: 4px; margin: 10px 0;">'
                    '<strong>当前图库图片预览:</strong><br>'
                    '<div style="display: flex; flex-wrap: wrap; margin-top: 8px;">{}'
                    '</div>'
                    '<p style="margin-top: 8px; color: #666; font-size: 12px;">'
                    '提示: 在下方"图库图片"字段中选择更多图片'
                    '</p>'
                    '</div>',
                    ''.join(images_html)
                )
        return "暂无图库图片，请在下方选择"
    gallery_preview.short_description = '图库预览'
    
    def copy_products_action(self, request, queryset):
        """复制选中的产品"""
        copied_count = 0
        
        for product in queryset:
            try:
                # 查找该产品的所有副本，提取最大编号
                base_slug = product.slug
                
                # 获取所有以base_slug开头并以数字结尾的副本
                existing_copies = Product.objects.filter(slug__regex=r'^{}-[0-9A-F]{{2}}$'.format(base_slug))
                
                # 提取现有副本的最大编号
                max_number = -1
                for copy in existing_copies:
                    # 从slug中提取数字部分
                    slug_parts = copy.slug.split('-')
                    if len(slug_parts) > 1:
                        try:
                            # 尝试将最后部分解析为16进制数字
                            num = int(slug_parts[-1], 16)
                            if num > max_number:
                                max_number = num
                        except ValueError:
                            continue
                
                # 计算下一个编号
                next_number = max_number + 1
                if next_number > 255:
                    raise ValueError("已达到最大副本数量(256个)")
                
                # 生成两位16进制编号 (01-FF)
                hex_code = format(next_number, '02x').upper()
                
                # 复制产品信息，排除主键和唯一字段
                product_dict = {
                    'name_zh': f"{product.name_zh} {hex_code}",
                    'name_en': product.name_en,
                    'slug': f"{base_slug}-{hex_code}",
                    'description_zh': product.description_zh,
                    'description_en': product.description_en,
                    'specifications_zh': product.specifications_zh,
                    'specifications_en': product.specifications_en,
                    'application_scenarios_zh': product.application_scenarios_zh,
                    'application_scenarios_en': product.application_scenarios_en,
                    'main_image': product.main_image,
                    'price': product.price,
                    'is_featured': product.is_featured,
                    'is_active': product.is_active,
                    'order': product.order + 10,  # 增加排序值避免冲突
                    'category': product.category
                }
                
                # 创建新产品
                new_product = Product.objects.create(**product_dict)
                
                # 复制图库图片
                if product.gallery_images.exists():
                    new_product.gallery_images.set(product.gallery_images.all())
                
                copied_count += 1
                
            except Exception as e:
                self.message_user(request, f"复制产品 {product.name_zh} 时出错: {str(e)}", level='error')
        
        if copied_count > 0:
            self.message_user(request, f"成功复制 {copied_count} 个产品")
    
    copy_products_action.short_description = "复制/新增选中产品"
    
    def activate_products_action(self, request, queryset):
        """激活选中产品"""
        queryset.update(is_active=True)
    activate_products_action.short_description = "激活所选产品"
    
    def deactivate_products_action(self, request, queryset):
        """停用选中产品"""
        queryset.update(is_active=False)
    deactivate_products_action.short_description = "停用所选产品"
    
    def feature_products_action(self, request, queryset):
        """推荐选中产品"""
        queryset.update(is_featured=True)
    feature_products_action.short_description = "推荐所选产品"
    
    def unfeature_products_action(self, request, queryset):
        """取消推荐选中产品"""
        queryset.update(is_featured=False)
    unfeature_products_action.short_description = "取消推荐所选产品"
    
    def change_view(self, request, object_id, form_url='', extra_context=None):
        """重写修改视图，添加复制产品按钮"""
        if request.method == 'POST' and '_copy' in request.POST:
            # 处理复制产品操作
            product = self.get_object(request, object_id)
            if product:
                try:
                    # 查找该产品的所有副本，提取最大编号
                    base_slug = product.slug
                    
                    # 获取所有以base_slug开头并以数字结尾的副本
                    existing_copies = Product.objects.filter(slug__regex=r'^{}-[0-9A-F]{{2}}$'.format(base_slug))
                    
                    # 提取现有副本的最大编号
                    max_number = 0
                    for copy in existing_copies:
                        # 从slug中提取数字部分
                        slug_parts = copy.slug.split('-')
                        if len(slug_parts) > 1:
                            try:
                                # 尝试将最后部分解析为16进制数字
                                num = int(slug_parts[-1], 16)
                                if num > max_number:
                                    max_number = num
                            except ValueError:
                                continue
                    
                    # 计算下一个编号
                    next_number = max_number + 1
                    if next_number > 255:
                        raise ValueError("已达到最大副本数量(256个)")
                    
                    # 生成两位16进制编号 (01-FF)
                    hex_code = format(next_number, '02x').upper()
                    
                    # 复制产品信息
                    product_dict = {
                        'name_zh': f"{product.name_zh} {hex_code}",
                        'name_en': product.name_en,
                        'slug': f"{base_slug}-{hex_code}",
                        'description_zh': product.description_zh,
                        'description_en': product.description_en,
                        'specifications_zh': product.specifications_zh,
                        'specifications_en': product.specifications_en,
                        'application_scenarios_zh': product.application_scenarios_zh,
                        'application_scenarios_en': product.application_scenarios_en,
                        'main_image': product.main_image,
                        'price': product.price,
                        'is_featured': product.is_featured,
                        'is_active': product.is_active,
                        'order': product.order + 10,
                        'category': product.category
                    }
                    
                    # 创建新产品
                    new_product = Product.objects.create(**product_dict)
                    
                    # 复制图库图片
                    if product.gallery_images.exists():
                        new_product.gallery_images.set(product.gallery_images.all())
                    
                    # 重定向到新产品编辑页面
                    from django.urls import reverse
                    from django.http import HttpResponseRedirect
                    return HttpResponseRedirect(reverse('admin:cms_product_change', args=[new_product.id]))
                    
                except Exception as e:
                    from django.contrib import messages
                    messages.error(request, f"复制产品时出错: {str(e)}")
        
        extra_context = extra_context or {}
        extra_context['show_copy_button'] = True
        return super().change_view(request, object_id, form_url, extra_context=extra_context)


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['name', 'email', 'company']
    readonly_fields = ['created_at', 'ip_address']
    actions = ['approve_messages', 'reject_messages']
    
    def approve_messages(self, request, queryset):
        queryset.update(status='approved')
    approve_messages.short_description = "审核通过所选留言"
    
    def reject_messages(self, request, queryset):
        queryset.update(status='rejected')
    reject_messages.short_description = "拒绝所选留言"

from .models import Media


class DateRangeFilter(admin.SimpleListFilter):
    """自定义日期范围过滤器"""
    title = '上传时间范围'
    parameter_name = 'upload_time_range'
    
    def lookups(self, request, model_admin):
        return [
            ('today', '今天'),
            ('this_week', '本周'),
            ('this_month', '本月'),
            ('last_7_days', '最近7天'),
            ('last_30_days', '最近30天'),
        ]
    
    def queryset(self, request, queryset):
        if self.value() == 'today':
            return queryset.filter(created_at__date=timezone.now().date())
        elif self.value() == 'this_week':
            start_date = timezone.now().date() - timedelta(days=timezone.now().weekday())
            return queryset.filter(created_at__date__gte=start_date)
        elif self.value() == 'this_month':
            return queryset.filter(created_at__month=timezone.now().month, created_at__year=timezone.now().year)
        elif self.value() == 'last_7_days':
            return queryset.filter(created_at__gte=timezone.now() - timedelta(days=7))
        elif self.value() == 'last_30_days':
            return queryset.filter(created_at__gte=timezone.now() - timedelta(days=30))
        return queryset

@admin.register(Media)
class MediaAdmin(admin.ModelAdmin):
    list_display = ['name', 'file_type', 'uploaded_by', 'product', 'is_public', 'created_at', 'file_preview']
    list_filter = [
        'file_type',
        'is_public', 
        'uploaded_by',
        'product',
        DateRangeFilter,
        'created_at'
    ]
    search_fields = ['name', 'uploaded_by__username', 'product__name_zh', 'product__name_en']
    readonly_fields = ['created_at', 'file_preview', 'duplicate_warning']
    list_per_page = 20
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        # 超级管理员可以看到所有文件
        if request.user.is_superuser:
            return qs
        # 编辑只能看到自己上传的文件
        return qs.filter(uploaded_by=request.user)
    
    def has_change_permission(self, request, obj=None):
        # 超级管理员可以修改所有文件
        if request.user.is_superuser:
            return True
        # 编辑只能修改自己上传的文件
        if obj is not None and obj.uploaded_by != request.user:
            return False
        return super().has_change_permission(request, obj)
    
    def has_delete_permission(self, request, obj=None):
        # 超级管理员可以删除所有文件
        if request.user.is_superuser:
            return True
        # 编辑只能删除自己上传的文件
        if obj is not None and obj.uploaded_by != request.user:
            return False
        return super().has_delete_permission(request, obj)
    
    def save_model(self, request, obj, form, change):
        # 自动设置上传者
        if not obj.uploaded_by_id:
            obj.uploaded_by = request.user
        super().save_model(request, obj, form, change)
    
    def file_preview(self, obj):
        if obj.is_image() and obj.file:
            return format_html('<img src="{}" style="width: 100px; height: 100px; object-fit: cover; border-radius: 4px;" />', obj.file.url)
        elif obj.file_type == 'video' and obj.file:
            return format_html('<video src="{}" style="width: 100px; height: 100px; object-fit: cover; border-radius: 4px;" controls></video>', obj.file.url)
        elif obj.file_type == 'document' and obj.file:
            return format_html('<div style="width: 100px; height: 100px; background: #f0f2f5; display: flex; align-items: center; justify-content: center; border-radius: 4px;"><span style="font-size: 12px;">📄 Document</span></div>')
        return "No Preview"
    file_preview.short_description = '文件预览'
    
    def duplicate_warning(self, obj):
        """显示重复文件名警告"""
        if obj.name:
            from django.core.exceptions import ValidationError
            try:
                # 检查文件名是否已存在（排除当前实例）
                existing_files = Media.objects.filter(name=obj.name)
                if obj.pk:  # 更新操作时排除当前实例
                    existing_files = existing_files.exclude(pk=obj.pk)
                
                if existing_files.exists():
                    duplicate_files = list(existing_files.values_list('id', flat=True))
                    return format_html(
                        '<div style="background: #fff3cd; border: 1px solid #ffeaa7; '
                        'color: #856404; padding: 10px; border-radius: 4px; margin: 10px 0;">'
                        '<strong>⚠️ 重复文件名警告:</strong><br>'
                        '文件名 "{}" 已被以下文件使用: {}<br>'
                        '建议修改文件名以避免冲突。'
                        '</div>',
                        obj.name, ', '.join(map(str, duplicate_files))
                    )
                else:
                    return format_html(
                        '<div style="background: #d4edda; border: 1px solid #c3e6cb; '
                        'color: #155724; padding: 10px; border-radius: 4px; margin: 10px 0;">'
                        '✅ 文件名唯一性检查通过'
                        '</div>'
                    )
                    
            except ValidationError as e:
                return format_html(
                    '<div style="background: #f8d7da; border: 1px solid #f5c6cb; '
                    'color: #721c24; padding: 10px; border-radius: 4px; margin: 10px 0;">'
                    '❌ 文件名验证错误: {}'
                    '</div>',
                    str(e)
                )
        return ""
    duplicate_warning.short_description = '重复文件警告'

@admin.register(About)
class AboutAdmin(admin.ModelAdmin):
    list_display = ['section_type', 'title_zh', 'title_en', 'title_de', 'title_ru', 'order', 'is_active']
    list_filter = ['section_type', 'is_active']
    search_fields = ['title_zh', 'title_en', 'title_de', 'title_ru', 'content_zh', 'content_en', 'content_de', 'content_ru']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = [
        ('基本信息', {
            'fields': ['section_type', 'order', 'is_active']
        }),
        ('多语言标题', {
            'fields': ['title_zh', 'title_en', 'title_de', 'title_ru']
        }),
        ('多语言内容', {
            'fields': ['content_zh', 'content_en', 'content_de', 'content_ru']
        }),
        ('图片', {
            'fields': ['image']
        }),
        ('系统信息', {
            'fields': ['created_at', 'updated_at'],
            'classes': ['collapse']
        })
    ]

@admin.register(HomeContent)
class HomeContentAdmin(admin.ModelAdmin):
    list_display = ['section_type', 'title_zh', 'order', 'is_active']
    list_filter = ['section_type', 'is_active']
    search_fields = ['title_zh', 'title_en', 'title_de', 'title_ru', 'content_zh', 'content_en', 'content_de', 'content_ru']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = [
        ('基本信息', {
            'fields': ['section_type', 'order', 'is_active']
        }),
        ('多语言标题', {
            'fields': ['title_zh', 'title_en', 'title_de', 'title_ru']
        }),
        ('多语言内容', {
            'fields': ['content_zh', 'content_en', 'content_de', 'content_ru']
        }),
        ('按钮设置', {
            'fields': ['button_text_zh', 'button_text_en', 'button_text_de', 'button_text_ru', 'button_link']
        }),
        ('图片', {
            'fields': ['image']
        }),
        ('系统信息', {
            'fields': ['created_at', 'updated_at'],
            'classes': ['collapse']
        })
    ]

@admin.register(ContactInfo)
class ContactInfoAdmin(admin.ModelAdmin):
    list_display = ['contact_type', 'label_zh', 'value_zh', 'order', 'is_active']
    list_filter = ['contact_type', 'is_active']
    search_fields = ['label_zh', 'label_en', 'label_de', 'label_ru', 'value_zh', 'value_en', 'value_de', 'value_ru']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = [
        ('基本信息', {
            'fields': ['contact_type', 'order', 'is_active']
        }),
        ('多语言标签', {
            'fields': ['label_zh', 'label_en', 'label_de', 'label_ru']
        }),
        ('多语言值', {
            'fields': ['value_zh', 'value_en', 'value_de', 'value_ru']
        }),
        ('图标设置', {
            'fields': ['icon']
        }),
        ('系统信息', {
            'fields': ['created_at', 'updated_at'],
            'classes': ['collapse']
        })
    ]
