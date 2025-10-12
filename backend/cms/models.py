from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings
import os
from datetime import datetime

# 为Media模型生成文件名
def media_file_upload_to(instance, filename):
    """生成媒体文件上传路径"""
    ext = filename.split('.')[-1]
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    if instance.product and instance.product.category and instance.product.name_zh:
        category_slug = instance.product.category.slug
        product_name = instance.product.name_zh.replace(' ', '_')
        filename = f"{category_slug}/{product_name}_{timestamp}.{ext}"
    else:
        filename = f"gallery/{timestamp}.{ext}"
    
    return filename

class ContentStatus(models.TextChoices):
    DRAFT = "draft", _("草稿")
    IN_REVIEW = "in_review", _("审核中")
    APPROVED = "approved", _("已批准")
    PUBLISHED = "published", _("已发布")
    ARCHIVED = "archived", _("已归档")


class Media(models.Model):
    """媒体文件模型"""
    MEDIA_TYPE_CHOICES = [
        ('image', _("图片")),
        ('video', _("视频")),
        ('document', _("文档")),
    ]
    
    file = models.FileField(_("文件"), upload_to=media_file_upload_to)
    name = models.CharField(_("文件名"), max_length=200)
    file_type = models.CharField(_("文件类型"), max_length=10, choices=MEDIA_TYPE_CHOICES, default='image')
    uploaded_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, verbose_name=_("上传者"))
    product = models.ForeignKey('Product', on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_("关联产品"))
    is_public = models.BooleanField(_("是否公开"), default=True)
    created_at = models.DateTimeField(_("创建时间"), auto_now_add=True)
    
    class Meta:
        verbose_name = _("媒体文件")
        verbose_name_plural = _("媒体文件")
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(fields=['name'], name='unique_media_name')
        ]
    
    def __str__(self):
        return f"{self.name} ({self.get_file_type_display()})"
    
    def get_file_url(self):
        return self.file.url if self.file else ''
    
    def is_image(self):
        return self.file_type == 'image'
    
    def get_thumbnail_url(self):
        if self.is_image() and self.file:
            return self.file.url
        return ''
    
    def save(self, *args, **kwargs):
        """保存时验证文件名唯一性"""
        # 检查文件名是否已存在（排除当前实例）
        if self.name:
            existing_files = Media.objects.filter(name=self.name)
            if self.pk:  # 更新操作时排除当前实例
                existing_files = existing_files.exclude(pk=self.pk)
            
            if existing_files.exists():
                from django.core.exceptions import ValidationError
                raise ValidationError(f"文件名 '{self.name}' 已存在，请使用不同的名称")
        
        super().save(*args, **kwargs)

# 在Product模型中添加方法用于生成图片文件名
def product_image_upload_to(instance, filename):
    """生成产品图片上传路径"""
    ext = filename.split('.')[-1]
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    if instance.category and instance.name_zh:
        category_slug = instance.category.slug
        product_name = instance.name_zh.replace(' ', '_')
        filename = f"{category_slug}/{product_name}_{timestamp}.{ext}"
    else:
        filename = f"temp/{timestamp}.{ext}"
    
    return filename

# 重新添加缺失的模型
class Page(models.Model):
    """页面模型"""
    status = models.CharField(
        _("发布状态"),
        max_length=20,
        choices=ContentStatus.choices,
        default=ContentStatus.DRAFT,
    )
    title_zh = models.CharField(_("中文标题"), max_length=200, default='未命名页面')
    title_en = models.CharField(_("英文标题"), max_length=200, blank=True)
    slug = models.SlugField(_("URL标识"), unique=True)
    content_zh = models.TextField(_("中文内容"), blank=True)
    content_en = models.TextField(_("英文内容"), blank=True)
    meta_description_zh = models.TextField(_("中文Meta描述"), blank=True)
    meta_description_en = models.TextField(_("英文Meta描述"), blank=True)
    meta_keywords_zh = models.TextField(_("中文Meta关键词"), blank=True)
    meta_keywords_en = models.TextField(_("英文Meta关键词"), blank=True)
    is_published = models.BooleanField(_("是否发布"), default=False)
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='submitted_pages',
        verbose_name=_("提交人"),
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_pages',
        verbose_name=_("审批人"),
    )
    reviewed_at = models.DateTimeField(_("审核时间"), null=True, blank=True)
    published_at = models.DateTimeField(_("发布时间"), null=True, blank=True)
    archived_at = models.DateTimeField(_("归档时间"), null=True, blank=True)
    reject_reason = models.TextField(_("驳回原因"), blank=True)
    created_at = models.DateTimeField(_("创建时间"), auto_now_add=True)
    updated_at = models.DateTimeField(_("更新时间"), auto_now=True)

    class Meta:
        verbose_name = _("页面")
        verbose_name_plural = _("页面")

    def __str__(self):
        return self.title_zh
    
    def generate_keywords_zh(self):
        """自动生成中文关键词"""
        import re
        from collections import Counter
        
        keywords = []
        
        # 从中文标题提取名词性词汇
        if self.title_zh:
            # 提取名词性词汇（简单的中文分词模拟）
            title_words = re.findall(r'[\u4e00-\u9fff]{2,}', self.title_zh)
            keywords.extend(title_words)
        
        # 从中文内容提取高频词
        if self.content_zh:
            # 提取内容中的关键词（2个字符以上的中文词汇）
            content_text = self.content_zh[:500]  # 只分析前500字符
            content_words = re.findall(r'[\u4e00-\u9fff]{2,}', content_text)
            
            # 统计词频，取前5个高频词
            word_counter = Counter(content_words)
            top_words = [word for word, count in word_counter.most_common(5) 
                        if word not in keywords and len(word) > 1]
            keywords.extend(top_words)
        
        # 添加行业通用关键词
        industry_keywords = [
            '工业设备', '阀门', '泵', '管道', '机械设备', '自动化', 
            '流体控制', '技术解决方案', '工业配件', '设备维修'
        ]
        keywords.extend(industry_keywords)
        
        # 去重并限制数量
        unique_keywords = list(set(keywords))
        
        # 按长度排序，优先保留较长的关键词
        unique_keywords.sort(key=len, reverse=True)
        
        # 返回前15个关键词，用逗号分隔
        return ', '.join(unique_keywords[:15])

class ProductCategory(models.Model):
    """产品分类模型"""
    name_zh = models.CharField(_("中文分类名称"), max_length=100)
    name_en = models.CharField(_("英文分类名称"), max_length=100, blank=True)
    slug = models.SlugField(_("URL标识"), unique=True)
    description_zh = models.TextField(_("中文分类描述"), blank=True)
    description_en = models.TextField(_("英文分类描述"), blank=True)
    order = models.IntegerField(_("排序"), default=0)
    is_active = models.BooleanField(_("是否激活"), default=True)
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, 
                             verbose_name=_("父级分类"), related_name='children')

    class Meta:
        verbose_name = _("产品分类")
        verbose_name_plural = _("产品分类")
        ordering = ['order']

    def __str__(self):
        return self.name_zh

class Product(models.Model):
    """产品模型"""
    name_zh = models.CharField(_("中文产品名称"), max_length=200, default='未命名产品')
    name_en = models.CharField(_("英文产品名称"), max_length=200, blank=True)
    slug = models.SlugField(_("URL标识"), unique=True)
    description_zh = models.TextField(_("中文产品描述"), blank=True)
    description_en = models.TextField(_("英文产品描述"), blank=True)
    description_de = models.TextField(_("德文产品描述"), blank=True)
    description_ru = models.TextField(_("俄文产品描述"), blank=True)
    specifications_zh = models.TextField(_("中文技术参数"), blank=True)
    specifications_en = models.TextField(_("英文技术参数"), blank=True)
    specifications_de = models.TextField(_("德文技术参数"), blank=True)
    specifications_ru = models.TextField(_("俄文技术参数"), blank=True)
    price = models.DecimalField(_("价格"), max_digits=10, decimal_places=2, blank=True, null=True)
    is_featured = models.BooleanField(_("是否推荐"), default=False)
    is_active = models.BooleanField(_("是否激活"), default=True)
    order = models.IntegerField(_("排序"), default=0)
    created_at = models.DateTimeField(_("创建时间"), auto_now_add=True)
    updated_at = models.DateTimeField(_("更新时间"), auto_now=True)
    category = models.ForeignKey(ProductCategory, on_delete=models.CASCADE, verbose_name=_("分类"))
    gallery_images = models.ManyToManyField('Media', blank=True, verbose_name=_("图库图片"), 
                                          related_name='product_gallery')
    main_image = models.ForeignKey('Media', on_delete=models.SET_NULL, null=True, blank=True, 
                                 verbose_name=_("主图"), related_name='product_main_image')

    class Meta:
        verbose_name = _("产品")
        verbose_name_plural = _("产品")
        ordering = ['order', '-created_at']

    def __str__(self):
        return self.name_zh
    
    def generate_keywords_zh(self):
        """自动生成中文关键词"""
        import re
        from collections import Counter
        
        keywords = []
        
        # 从中文产品名称提取关键词
        if self.name_zh:
            name_words = re.findall(r'[\u4e00-\u9fff]{2,}', self.name_zh)
            keywords.extend(name_words)
        
        # 从中文描述提取高频词
        if self.description_zh:
            desc_text = self.description_zh[:300]
            desc_words = re.findall(r'[\u4e00-\u9fff]{2,}', desc_text)
            word_counter = Counter(desc_words)
            top_words = [word for word, count in word_counter.most_common(5) 
                        if word not in keywords and len(word) > 1]
            keywords.extend(top_words)
        
        # 从技术参数提取关键词
        if self.specifications_zh:
            spec_text = self.specifications_zh[:200]
            spec_words = re.findall(r'[\u4e00-\u9fff]{2,}', spec_text)
            keywords.extend(spec_words[:3])  # 取前3个参数关键词
        
        # 从应用场景提取关键词
        if self.application_scenarios_zh:
            scenario_text = self.application_scenarios_zh[:200]
            scenario_words = re.findall(r'[\u4e00-\u9fff]{2,}', scenario_text)
            keywords.extend(scenario_words[:3])  # 取前3个场景关键词
        
        # 添加分类相关关键词
        if hasattr(self, 'category_id') and self.category_id:
            # 使用category_id检查而避免直接访问category属性
            try:
                from .models import ProductCategory
                category = ProductCategory.objects.get(id=self.category_id)
                if category.name_zh:
                    category_words = re.findall(r'[\u4e00-\u9fff]{2,}', category.name_zh)
                    keywords.extend(category_words)
            except (ProductCategory.DoesNotExist, AttributeError):
                pass  # 忽略分类不存在的错误
        
        # 添加产品类型通用关键词
        product_keywords = [
            '工业阀门', '泵设备', '管道系统', '机械设备', '工业配件',
            '液压系统', '气动元件', '自动化设备', '控制阀门', '流体设备',
            '优质产品', '可靠性能', '技术先进', '使用寿命长', '维护方便'
        ]
        keywords.extend(product_keywords)
        
        # 去重并限制数量
        unique_keywords = list(set(keywords))
        unique_keywords.sort(key=len, reverse=True)  # 按长度排序
        
        return ', '.join(unique_keywords[:15])

class Message(models.Model):
    """留言模型"""
    STATUS_CHOICES = [
        ('pending', _('待审核')),
        ('approved', _('已审核')),
        ('rejected', _('已拒绝')),
    ]
    
    name = models.CharField(_("姓名"), max_length=100)
    email = models.EmailField(_("邮箱"))
    phone = models.CharField(_("电话"), max_length=20, blank=True)
    company = models.CharField(_("公司"), max_length=200, blank=True)
    subject = models.CharField(_("主题"), max_length=200, blank=True, default=_('留言咨询'))
    content = models.TextField(_("留言内容"))
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_("关联用户")
    )
    status = models.CharField(_("状态"), max_length=10, choices=STATUS_CHOICES, default='pending')
    is_read = models.BooleanField(_("是否已读"), default=False)
    is_important = models.BooleanField(_("是否重要"), default=False)
    ip_address = models.GenericIPAddressField(_("IP地址"), blank=True, null=True)
    created_at = models.DateTimeField(_("创建时间"), auto_now_add=True)

    class Meta:
        verbose_name = _("留言")
        verbose_name_plural = _("留言")
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.subject}"

class About(models.Model):
    """关于我们页面内容模型"""
    SECTION_CHOICES = [
        ('company_intro', _('公司简介')),
        ('development_history', _('发展历程')),
        ('core_values', _('核心价值观')),
    ]
    
    section_type = models.CharField(_('区块类型'), max_length=20, choices=SECTION_CHOICES, default='company_intro')
    title_zh = models.CharField(_('中文标题'), max_length=200, default='')
    title_en = models.CharField(_('英文标题'), max_length=200, blank=True)
    title_de = models.CharField(_('德文标题'), max_length=200, blank=True)
    title_ru = models.CharField(_('俄文标题'), max_length=200, blank=True)
    content_zh = models.TextField(_('中文内容'), blank=True)
    content_en = models.TextField(_('英文内容'), blank=True)
    content_de = models.TextField(_('德文内容'), blank=True)
    content_ru = models.TextField(_('俄文内容'), blank=True)
    image = models.ImageField(_('图片'), upload_to='about/', blank=True, null=True)
    order = models.IntegerField(_('排序'), default=0)
    status = models.CharField(
        _('发布状态'),
        max_length=20,
        choices=ContentStatus.choices,
        default=ContentStatus.DRAFT,
    )
    is_active = models.BooleanField(_('是否激活'), default=True)
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='submitted_about_sections',
        verbose_name=_('提交人'),
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_about_sections',
        verbose_name=_('审批人'),
    )
    reviewed_at = models.DateTimeField(_('审核时间'), null=True, blank=True)
    published_at = models.DateTimeField(_('发布时间'), null=True, blank=True)
    archived_at = models.DateTimeField(_('归档时间'), null=True, blank=True)
    reject_reason = models.TextField(_('驳回原因'), blank=True)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('关于我们内容')
        verbose_name_plural = _('关于我们内容')
        ordering = ['order', 'created_at']

    def __str__(self):
        return f"{self.get_section_type_display()} - {self.title_zh}"

class HomeContent(models.Model):
    """首页内容管理模型"""
    SECTION_CHOICES = [
        ('hero_banner', _('主横幅')),
        ('feature_section', _('特色板块')),
        ('value_proposition', _('价值主张')),
        ('cta_section', _('行动号召')),
    ]
    
    section_type = models.CharField(_('区块类型'), max_length=20, choices=SECTION_CHOICES, default='hero_banner')
    title_zh = models.CharField(_('中文标题'), max_length=200, default='')
    title_en = models.CharField(_('英文标题'), max_length=200, blank=True)
    title_de = models.CharField(_('德文标题'), max_length=200, blank=True)
    title_ru = models.CharField(_('俄文标题'), max_length=200, blank=True)
    content_zh = models.TextField(_('中文内容'), blank=True)
    content_en = models.TextField(_('英文内容'), blank=True)
    content_de = models.TextField(_('德文内容'), blank=True)
    content_ru = models.TextField(_('俄文内容'), blank=True)
    image = models.ImageField(_('图片'), upload_to='home/', blank=True, null=True)
    button_text_zh = models.CharField(_('中文按钮文字'), max_length=50, blank=True)
    button_text_en = models.CharField(_('英文按钮文字'), max_length=50, blank=True)
    button_text_de = models.CharField(_('德文按钮文字'), max_length=50, blank=True)
    button_text_ru = models.CharField(_('俄文按钮文字'), max_length=50, blank=True)
    button_link = models.CharField(_('按钮链接'), max_length=200, blank=True)
    order = models.IntegerField(_('排序'), default=0)
    status = models.CharField(
        _('发布状态'),
        max_length=20,
        choices=ContentStatus.choices,
        default=ContentStatus.DRAFT,
    )
    is_active = models.BooleanField(_('是否激活'), default=True)
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='submitted_home_contents',
        verbose_name=_('提交人'),
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_home_contents',
        verbose_name=_('审批人'),
    )
    reviewed_at = models.DateTimeField(_('审核时间'), null=True, blank=True)
    published_at = models.DateTimeField(_('发布时间'), null=True, blank=True)
    archived_at = models.DateTimeField(_('归档时间'), null=True, blank=True)
    reject_reason = models.TextField(_('驳回原因'), blank=True)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('首页内容')
        verbose_name_plural = _('首页内容')
        ordering = ['order', 'created_at']

    def __str__(self):
        return f"{self.get_section_type_display()} - {self.title_zh}"

class ContactInfo(models.Model):
    """联系信息管理模型"""
    CONTACT_TYPE_CHOICES = [
        ('address', _('地址')),
        ('phone', _('电话')),
        ('email', _('邮箱')),
        ('social', _('社交媒体')),
        ('business_hours', _('营业时间')),
    ]
    
    contact_type = models.CharField(_('联系类型'), max_length=20, choices=CONTACT_TYPE_CHOICES, default='address')
    label_zh = models.CharField(_('中文标签'), max_length=100, default='')
    label_en = models.CharField(_('英文标签'), max_length=100, blank=True)
    label_de = models.CharField(_('德文标签'), max_length=100, blank=True)
    label_ru = models.CharField(_('俄文标签'), max_length=100, blank=True)
    value_zh = models.CharField(_('中文值'), max_length=200, default='')
    value_en = models.CharField(_('英文值'), max_length=200, blank=True)
    value_de = models.CharField(_('德文值'), max_length=200, blank=True)
    value_ru = models.CharField(_('俄文值'), max_length=200, blank=True)
    icon = models.CharField(_('图标类名'), max_length=50, blank=True, help_text=_('例如: el-icon-location'))
    order = models.IntegerField(_('排序'), default=0)
    status = models.CharField(
        _('发布状态'),
        max_length=20,
        choices=ContentStatus.choices,
        default=ContentStatus.DRAFT,
    )
    is_active = models.BooleanField(_('是否激活'), default=True)
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='submitted_contact_infos',
        verbose_name=_('提交人'),
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_contact_infos',
        verbose_name=_('审批人'),
    )
    reviewed_at = models.DateTimeField(_('审核时间'), null=True, blank=True)
    published_at = models.DateTimeField(_('发布时间'), null=True, blank=True)
    archived_at = models.DateTimeField(_('归档时间'), null=True, blank=True)
    reject_reason = models.TextField(_('驳回原因'), blank=True)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('联系信息')
        verbose_name_plural = _('联系信息')
        ordering = ['order', 'created_at']

    def __str__(self):
        return f"{self.get_contact_type_display()} - {self.label_zh}"


class ContentAuditLog(models.Model):
    """内容审计日志"""

    content_type = models.CharField(_('内容类型'), max_length=50)
    object_id = models.CharField(_('对象标识'), max_length=64)
    action = models.CharField(_('操作动作'), max_length=50)
    from_status = models.CharField(_('原状态'), max_length=20, blank=True)
    to_status = models.CharField(_('目标状态'), max_length=20, blank=True)
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='content_audit_logs',
        verbose_name=_('执行人'),
    )
    notes = models.TextField(_('备注'), blank=True)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)

    class Meta:
        verbose_name = _('内容审计日志')
        verbose_name_plural = _('内容审计日志')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.content_type}:{self.object_id} {self.action}"


class Cart(models.Model):
    """用户购物车模型"""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='carts',
        verbose_name=_('用户')
    )
    product = models.ForeignKey(
        Product, 
        on_delete=models.CASCADE, 
        related_name='cart_items',
        verbose_name=_('产品')
    )
    quantity = models.PositiveIntegerField(_('数量'), default=1)
    notes = models.TextField(_('备注'), blank=True)
    created_at = models.DateTimeField(_('创建时间'), auto_now_add=True)
    updated_at = models.DateTimeField(_('更新时间'), auto_now=True)

    class Meta:
        verbose_name = _('购物车')
        verbose_name_plural = _('购物车')
        unique_together = ['user', 'product']  # 确保每个用户的每个产品只有一个购物车项
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.product.name_zh} ({self.quantity})"

