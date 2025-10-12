from rest_framework import serializers

from .models import (
    About,
    Cart,
    ContactInfo,
    HomeContent,
    Media,
    Message,
    Page,
    Product,
    ProductCategory,
)


class ContentWorkflowFieldsMixin(serializers.Serializer):
    status = serializers.CharField(read_only=True)
    submitted_by = serializers.PrimaryKeyRelatedField(read_only=True)
    approved_by = serializers.PrimaryKeyRelatedField(read_only=True)
    reviewed_at = serializers.DateTimeField(read_only=True)
    published_at = serializers.DateTimeField(read_only=True)
    archived_at = serializers.DateTimeField(read_only=True)
    reject_reason = serializers.CharField(read_only=True)

class PageSerializer(ContentWorkflowFieldsMixin, serializers.ModelSerializer):
    class Meta:
        model = Page
        fields = [
            'id',
            'title_zh',
            'title_en',
            'slug',
            'content_zh',
            'content_en',
            'meta_description_zh',
            'meta_description_en',
            'meta_keywords_zh',
            'meta_keywords_en',
            'is_published',
            'status',
            'submitted_by',
            'approved_by',
            'reviewed_at',
            'published_at',
            'archived_at',
            'reject_reason',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'is_published',
            'status',
            'submitted_by',
            'approved_by',
            'reviewed_at',
            'published_at',
            'archived_at',
            'reject_reason',
            'created_at',
            'updated_at',
        ]

class ProductCategorySerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()
    
    class Meta:
        model = ProductCategory
        fields = ['id', 'name_zh', 'name_en', 'slug', 'description_zh', 'description_en', 
                 'order', 'is_active', 'parent', 'children']
    
    def get_children(self, obj):
        """获取子分类"""
        children = obj.children.filter(is_active=True).order_by('order')
        return ProductCategorySerializer(children, many=True).data

class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.SerializerMethodField()
    gallery_images = serializers.SerializerMethodField()
    main_image_data = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = ['id', 'category', 'category_name', 'name_zh', 'name_en', 'slug', 
                 'description_zh', 'description_en', 'description_de', 'description_ru',
                 'specifications_zh', 'specifications_en', 'specifications_de', 'specifications_ru',
                 'main_image', 'main_image_data', 'price',
                 'is_featured', 'is_active', 'order', 'created_at', 'updated_at', 'gallery_images']
    
    def get_gallery_images(self, obj):
        """获取产品图库图片"""
        gallery_images = obj.gallery_images.filter(is_public=True).order_by('-created_at')
        return [
            {
                'id': img.id,
                'name': img.name,
                'file': img.file.url if img.file else None,
                'file_type': img.file_type,
                'created_at': img.created_at
            }
            for img in gallery_images
        ]
    
    def get_category_name(self, obj):
        """获取分类名称（根据请求语言选择中文或英文）"""
        if not obj.category:
            return ""
        
        # 获取请求对象
        request = self.context.get('request')
        if request:
            # 从Accept-Language头部获取语言偏好
            accept_language = request.META.get('HTTP_ACCEPT_LANGUAGE', '')
            if 'en' in accept_language.lower():
                return obj.category.name_en or obj.category.name_zh
            elif 'zh' in accept_language.lower():
                return obj.category.name_zh or obj.category.name_en
        
        # 默认返回中文名称
        return obj.category.name_zh or obj.category.name_en
    
    def get_main_image_data(self, obj):
        """获取主图详细信息"""
        if obj.main_image:
            return {
                'id': obj.main_image.id,
                'name': obj.main_image.name,
                'file': obj.main_image.file.url if obj.main_image.file else None,
                'file_type': obj.main_image.file_type,
                'created_at': obj.main_image.created_at
            }
        return None

class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = '__all__'
        read_only_fields = ['status', 'ip_address', 'created_at']
    
    def validate_name(self, value):
        """验证姓名字段"""
        if len(value.strip()) < 2:
            raise serializers.ValidationError("姓名至少需要2个字符")
        if len(value) > 100:
            raise serializers.ValidationError("姓名不能超过100个字符")
        return value.strip()
    
    def validate_email(self, value):
        """验证邮箱字段"""
        if not value:
            raise serializers.ValidationError("邮箱不能为空")
        # 基本的邮箱格式验证
        if '@' not in value or '.' not in value:
            raise serializers.ValidationError("请输入有效的邮箱地址")
        return value.lower().strip()
    
    def validate_phone(self, value):
        """验证电话字段"""
        if value:  # 电话是可选的，但如果提供了就验证
            # 移除所有非数字字符
            cleaned_phone = ''.join(filter(str.isdigit, value))
            if len(cleaned_phone) < 8:
                raise serializers.ValidationError("电话号码格式不正确")
            if len(cleaned_phone) > 15:
                raise serializers.ValidationError("电话号码过长")
            return cleaned_phone
        return value
    
    def validate_content(self, value):
        """验证留言内容"""
        value = value.strip()
        
        # 临时禁用所有内容验证逻辑
        return value
    
    def validate_company(self, value):
        """验证公司字段"""
        if value and len(value) > 200:
            raise serializers.ValidationError("公司名称不能超过200个字符")
        return value.strip() if value else value

class AboutSerializer(ContentWorkflowFieldsMixin, serializers.ModelSerializer):
    class Meta:
        model = About
        fields = [
            'id',
            'section_type',
            'title_zh',
            'title_en',
            'title_de',
            'title_ru',
            'content_zh',
            'content_en',
            'content_de',
            'content_ru',
            'image',
            'order',
            'is_active',
            'status',
            'submitted_by',
            'approved_by',
            'reviewed_at',
            'published_at',
            'archived_at',
            'reject_reason',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'status',
            'submitted_by',
            'approved_by',
            'reviewed_at',
            'published_at',
            'archived_at',
            'reject_reason',
            'created_at',
            'updated_at',
        ]

class MediaSerializer(serializers.ModelSerializer):
    file_url = serializers.SerializerMethodField()
    thumbnail_url = serializers.SerializerMethodField()
    uploaded_by_username = serializers.CharField(source='uploaded_by.username', read_only=True)
    product_name = serializers.CharField(source='product.name_zh', read_only=True)
    
    class Meta:
        model = Media
        fields = ['id', 'name', 'file', 'file_url', 'thumbnail_url', 'file_type', 
                 'uploaded_by', 'uploaded_by_username', 'product', 'product_name',
                 'is_public', 'created_at']
        read_only_fields = ['created_at', 'uploaded_by']
    
    def get_file_url(self, obj):
        return obj.file.url if obj.file else None
    
    def get_thumbnail_url(self, obj):
        return obj.get_thumbnail_url()
    
    def validate_name(self, value):
        """验证文件名唯一性"""
        if not value:
            raise serializers.ValidationError("文件名不能为空")
        
        # 检查是否已存在同名文件
        existing_files = Media.objects.filter(name=value)
        if self.instance:  # 更新操作时排除当前实例
            existing_files = existing_files.exclude(id=self.instance.id)
        
        if existing_files.exists():
            raise serializers.ValidationError("文件名已存在，请使用不同的名称")
        
        return value
    
    def validate_file(self, value):
        """验证文件"""
        if not value:
            raise serializers.ValidationError("请选择要上传的文件")
        
        # 检查文件大小 (最大10MB)
        max_size = 10 * 1024 * 1024  # 10MB
        if value.size > max_size:
            raise serializers.ValidationError("文件大小不能超过10MB")
        
        # 检查文件类型
        allowed_types = ['image/jpeg', 'image/png', 'image/gif', 'image/webp', 
                        'video/mp4', 'video/avi', 'video/mov',
                        'application/pdf', 'application/msword', 
                        'application/vnd.openxmlformats-officedocument.wordprocessingml.document']
        
        if value.content_type not in allowed_types:
            raise serializers.ValidationError("不支持的文件类型")
        
        return value

class HomeContentSerializer(ContentWorkflowFieldsMixin, serializers.ModelSerializer):
    class Meta:
        model = HomeContent
        fields = [
            'id',
            'section_type',
            'title_zh',
            'title_en',
            'title_de',
            'title_ru',
            'content_zh',
            'content_en',
            'content_de',
            'content_ru',
            'image',
            'button_text_zh',
            'button_text_en',
            'button_text_de',
            'button_text_ru',
            'button_link',
            'order',
            'is_active',
            'status',
            'submitted_by',
            'approved_by',
            'reviewed_at',
            'published_at',
            'archived_at',
            'reject_reason',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'status',
            'submitted_by',
            'approved_by',
            'reviewed_at',
            'published_at',
            'archived_at',
            'reject_reason',
            'created_at',
            'updated_at',
        ]

class ContactInfoSerializer(ContentWorkflowFieldsMixin, serializers.ModelSerializer):
    class Meta:
        model = ContactInfo
        fields = [
            'id',
            'contact_type',
            'label_zh',
            'label_en',
            'label_de',
            'label_ru',
            'value_zh',
            'value_en',
            'value_de',
            'value_ru',
            'icon',
            'order',
            'is_active',
            'status',
            'submitted_by',
            'approved_by',
            'reviewed_at',
            'published_at',
            'archived_at',
            'reject_reason',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'status',
            'submitted_by',
            'approved_by',
            'reviewed_at',
            'published_at',
            'archived_at',
            'reject_reason',
            'created_at',
            'updated_at',
        ]


class CartSerializer(serializers.ModelSerializer):
    product_name_zh = serializers.CharField(source='product.name_zh', read_only=True)
    product_name_en = serializers.CharField(source='product.name_en', read_only=True)
    product_slug = serializers.CharField(source='product.slug', read_only=True)
    product_price = serializers.DecimalField(source='product.price', read_only=True, max_digits=10, decimal_places=2)
    
    class Meta:
        model = Cart
        fields = ['id', 'user', 'product', 'product_name_zh', 'product_name_en', 
                 'product_slug', 'product_price', 'quantity', 'notes', 
                 'created_at', 'updated_at']
        read_only_fields = ['user', 'created_at', 'updated_at']


class UserMessageSerializer(serializers.ModelSerializer):
    """用户留言序列化器"""
    
    class Meta:
        model = Message
        fields = ['id', 'name', 'email', 'phone', 'company', 'content', 
                 'status', 'ip_address', 'created_at']
        read_only_fields = ['status', 'ip_address', 'created_at']

