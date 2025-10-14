from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
import pandas as pd
import os
from io import BytesIO
from django.http import HttpResponse
from django.utils import timezone
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings
from django.db import models

from .models import Page, ProductCategory, Product, Message, About, Media, ContactInfo, Cart, ContentStatus
from .permissions import IsContentEditor, IsContentPublisher, IsContentReviewer
from .serializers import (
    PageSerializer,
    ProductCategorySerializer,
    ProductSerializer,
    MessageSerializer,
    AboutSerializer,
    MediaSerializer,
    ContactInfoSerializer,
    CartSerializer,
    UserMessageSerializer,
)
from .services import (
    WorkflowContext,
    approve_content,
    archive_content,
    contact_info_changed,
    publish_content,
    reject_content,
    submit_for_review,
)

class PageViewSet(viewsets.ModelViewSet):
    queryset = Page.objects.filter(is_published=True)
    serializer_class = PageSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'slug'


class AdminPageViewSet(viewsets.ModelViewSet):
    queryset = Page.objects.all()
    serializer_class = PageSerializer
    permission_classes = [permissions.IsAuthenticated, IsContentEditor]

    def get_permissions(self):
        if self.action in {"approve", "reject"}:
            permission_classes = [permissions.IsAuthenticated, IsContentReviewer]
        elif self.action in {"publish", "archive"}:
            permission_classes = [permissions.IsAuthenticated, IsContentPublisher]
        else:
            permission_classes = [permissions.IsAuthenticated, IsContentEditor]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        serializer.save(status='draft', submitted_by=self.request.user)

    @action(detail=True, methods=['post'])
    def submit(self, request, pk=None):
        page = self.get_object()
        submit_for_review(WorkflowContext(content=page, actor=request.user, notes=request.data.get('notes', '')))
        return Response(PageSerializer(page).data)

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        page = self.get_object()
        approve_content(WorkflowContext(content=page, actor=request.user, notes=request.data.get('notes', '')))
        return Response(PageSerializer(page).data)

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        page = self.get_object()
        reject_content(WorkflowContext(content=page, actor=request.user, notes=request.data.get('notes', '')))
        return Response(PageSerializer(page).data)

    @action(detail=True, methods=['post'])
    def publish(self, request, pk=None):
        page = self.get_object()
        publish_content(WorkflowContext(content=page, actor=request.user, notes=request.data.get('notes', '')))
        return Response(PageSerializer(page).data)

    @action(detail=True, methods=['post'])
    def archive(self, request, pk=None):
        page = self.get_object()
        archive_content(WorkflowContext(content=page, actor=request.user, notes=request.data.get('notes', '')))
        return Response(PageSerializer(page).data)

class ProductCategoryViewSet(viewsets.ModelViewSet):
    queryset = ProductCategory.objects.filter(is_active=True)
    serializer_class = ProductCategorySerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'slug'
    
    def get_queryset(self):
        """根据查询参数返回不同的分类集合"""
        queryset = super().get_queryset()
        
        # 默认只返回顶级分类（没有父级的分类）
        parent_id = self.request.query_params.get('parent', None)
        if parent_id is None:
            queryset = queryset.filter(parent__isnull=True)
        elif parent_id == 'all':
            # 返回所有分类（包括子分类）
            pass
        else:
            # 返回指定父级的子分类
            queryset = queryset.filter(parent_id=parent_id)
            
        return queryset.order_by('order')
    
    @action(detail=False, methods=['get'])
    def tree(self, request):
        """获取完整的分类树结构"""
        top_level_categories = ProductCategory.objects.filter(
            is_active=True, parent__isnull=True
        ).order_by('order')
        
        serializer = self.get_serializer(top_level_categories, many=True)
        return Response(serializer.data)

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.filter(is_active=True)
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'slug'
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def bulk_import(self, request):
        """批量导入产品"""
        if 'file' not in request.FILES:
            return Response({'error': '请上传文件'}, status=status.HTTP_400_BAD_REQUEST)
        
        uploaded_file = request.FILES['file']
        
        try:
            # 读取Excel文件
            if uploaded_file.name.endswith('.xlsx') or uploaded_file.name.endswith('.xls'):
                df = pd.read_excel(uploaded_file)
            elif uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file)
            else:
                return Response({'error': '只支持Excel或CSV文件'}, status=status.HTTP_400_BAD_REQUEST)
            
            # 验证必需的列
            required_columns = ['name_zh', 'category']
            for col in required_columns:
                if col not in df.columns:
                    return Response({'error': f'缺少必需列: {col}'}, status=status.HTTP_400_BAD_REQUEST)
            
            imported_count = 0
            errors = []
            
            for index, row in df.iterrows():
                try:
                    # 获取或创建分类
                    category_name = row['category']
                    category, created = ProductCategory.objects.get_or_create(
                        name_zh=category_name,
                        defaults={'slug': category_name.lower().replace(' ', '-')}
                    )
                    
                    # 创建产品
                    product_data = {
                        'name_zh': row['name_zh'],
                        'name_en': row.get('name_en', ''),
                        'description_zh': row.get('description_zh', ''),
                        'description_en': row.get('description_en', ''),
                        'description_de': row.get('description_de', ''),
                        'description_ru': row.get('description_ru', ''),
                        'specifications_zh': row.get('specifications_zh', ''),
                        'specifications_en': row.get('specifications_en', ''),
                        'specifications_de': row.get('specifications_de', ''),
                        'specifications_ru': row.get('specifications_ru', ''),
                        'price': row.get('price'),
                        'is_featured': row.get('is_featured', False),
                        'is_active': row.get('is_active', True),
                        'order': row.get('order', 0),
                        'category': category
                    }
                    
                    # 处理空值
                    for key, value in product_data.items():
                        if pd.isna(value):
                            product_data[key] = None if key == 'price' else ''
                    
                    Product.objects.create(**product_data)
                    imported_count += 1
                    
                except Exception as e:
                    errors.append(f"第{index + 2}行错误: {str(e)}")
            
            result = {
                'imported_count': imported_count,
                'total_count': len(df),
                'errors': errors
            }
            
            if errors:
                return Response({'warning': f'成功导入 {imported_count} 个产品，但有 {len(errors)} 个错误', 'details': errors}, 
                              status=status.HTTP_207_MULTI_STATUS)
            else:
                return Response({'success': f'成功导入 {imported_count} 个产品'}, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({'error': f'文件处理错误: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'], permission_classes=[permissions.AllowAny])
    def download_template(self, request):
        """下载导入模板"""
        # 创建示例数据
        sample_data = [
            ['工业阀门', '阀门', 'Industrial Valve', '高品质工业阀门', 'High quality industrial valve', 
             '材质:不锈钢,压力:10MPa', 'Material:Stainless steel,Pressure:10MPa', 
             '石油化工,电力系统', 'Petrochemical,Power system', 1999.99, True, True, 1],
            ['泵设备', '泵', 'Pump Equipment', '高效能水泵', 'High efficiency water pump',
             '流量:100m³/h,扬程:50m', 'Flow:100m³/h,Head:50m',
             '水利工程,市政供水', 'Water conservancy,Municipal water supply', 2999.99, False, True, 2]
        ]
        
        columns = [
            'name_zh', 'category', 'name_en', 'description_zh', 'description_en', 'description_de', 'description_ru',
            'specifications_zh', 'specifications_en', 'specifications_de', 'specifications_ru',
            'price', 'is_featured', 'is_active', 'order'
        ]
        
        df = pd.DataFrame(sample_data, columns=columns)
        
        # 创建HTTP响应
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename="product_import_template.xlsx"'
        
        with pd.ExcelWriter(response, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='产品导入模板', index=False)
            
            # 添加说明工作表
            instructions = pd.DataFrame({
                '字段名': columns,
                '说明': [
                    '中文产品名称 (必填)',
                    '产品分类 (必填，会自动创建不存在的分类)',
                    '英文产品名称',
                    '中文产品描述', 
                    '英文产品描述',
                    '中文技术参数',
                    '英文技术参数',
                    '中文应用场景',
                    '英文应用场景',
                    '价格 (数字)',
                    '是否推荐 (true/false)',
                    '是否激活 (true/false)',
                    '排序 (数字)'
                ],
                '示例': [
                    '工业阀门',
                    '阀门',
                    'Industrial Valve',
                    '高品质工业阀门描述',
                    'High quality industrial valve description',
                    '材质:不锈钢,压力:10MPa',
                    'Material:Stainless steel,Pressure:10MPa',
                    '石油化工,电力系统',
                    'Petrochemical,Power system',
                    '1999.99',
                    'true',
                    'true',
                    '1'
                ]
            })
            instructions.to_excel(writer, sheet_name='字段说明', index=False)
        
        return response

class MessageViewSet(viewsets.ModelViewSet):
    queryset = Message.objects.all()
    serializer_class = MessageSerializer
    permission_classes = [permissions.AllowAny]
    
    def perform_create(self, serializer):
        if self.request:
            # 检查提交频率限制（仅在启用时检查）
            ip_address = self.get_client_ip()
            
            # 检查是否启用频率限制
            if getattr(settings, 'ENABLE_RATE_LIMITING', False):
                if self.is_rate_limited(ip_address):
                    from rest_framework import serializers
                    # 根据Accept-Language头部返回多语言错误消息
                    accept_language = self.request.META.get('HTTP_ACCEPT_LANGUAGE', '')
                    error_message = self.get_rate_limit_message(accept_language)
                    raise serializers.ValidationError(error_message)
            
            # 如果用户已登录，自动关联用户
            save_data = {'ip_address': ip_address}
            if self.request.user.is_authenticated:
                save_data['user'] = self.request.user
            
            # 直接保存消息，不发送邮件通知
            serializer.save(**save_data)
        else:
            serializer.save()
    
    def is_rate_limited(self, ip_address):
        """检查IP地址提交频率限制"""
        from django.core.cache import cache
        from datetime import timedelta
        
        # 每个IP地址5分钟内最多提交3次
        cache_key = f'message_submit_{ip_address}'
        submit_count = cache.get(cache_key, 0)
        
        if submit_count >= 3:
            return True
        
        # 增加计数并设置过期时间
        cache.set(cache_key, submit_count + 1, timeout=300)  # 5分钟
        return False
    
    @action(detail=False, methods=['get'], permission_classes=[permissions.AllowAny])
    def export_messages(self, request):
        """批量导出留言数据"""
        try:
            # 获取查询参数
            status_filter = request.query_params.get('status', '')
            start_date = request.query_params.get('start_date', '')
            end_date = request.query_params.get('end_date', '')
            
            # 构建查询条件
            queryset = Message.objects.all()
            
            if status_filter:
                queryset = queryset.filter(status=status_filter)
            
            if start_date:
                queryset = queryset.filter(created_at__gte=start_date)
            
            if end_date:
                queryset = queryset.filter(created_at__lte=end_date)
            
            # 创建DataFrame
            data = []
            for message in queryset:
                data.append({
                    '姓名': message.name,
                    '邮箱': message.email,
                    '电话': message.phone or '',
                    '公司': message.company or '',
                    '留言内容': message.content,
                    '状态': message.get_status_display(),
                    'IP地址': message.ip_address or '',
                    '提交时间': message.created_at.strftime('%Y-%m-%d %H:%M:%S')
                })
            
            df = pd.DataFrame(data)
            
            # 创建Excel文件
            output = BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='客户留言', index=False)
                
                # 自动调整列宽
                worksheet = writer.sheets['客户留言']
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width
            
            output.seek(0)
            
            # 创建HTTP响应
            filename = f"客户留言导出_{timezone.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            response = HttpResponse(
                output.getvalue(),
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            
            return response
            
        except Exception as e:
            return Response({'error': f'导出失败: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def send_notification_email(self, message):
        """发送留言通知邮件"""
        try:
            subject = f"新留言通知 - {message.name}"
            
            # 渲染邮件模板
            context = {
                'message': message,
                'site_name': 'Linden CLI'
            }
            
            html_message = render_to_string('email/message_notification.html', context)
            plain_message = render_to_string('email/message_notification.txt', context)
            
            # 发送邮件给管理员
            send_mail(
                subject=subject,
                message=plain_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=['admin@example.com'],  # 替换为实际的管理员邮箱
                html_message=html_message,
                fail_silently=True
            )
            
            # 发送确认邮件给用户
            if message.email:
                user_subject = f"留言确认 - {message.name}"
                user_html_message = render_to_string('email/message_confirmation.html', context)
                user_plain_message = render_to_string('email/message_confirmation.txt', context)
                
                send_mail(
                    subject=user_subject,
                    message=user_plain_message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[message.email],
                    html_message=user_html_message,
                    fail_silently=True
                )
                
        except Exception as e:
            # 邮件发送失败不影响主要业务，记录日志即可
            print(f"邮件发送失败: {str(e)}")
    
    def get_client_ip(self):
        x_forwarded_for = self.request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = self.request.META.get('REMOTE_ADDR')
        return ip
    
    def get_rate_limit_message(self, accept_language):
        """根据Accept-Language头部返回多语言限速错误消息"""
        # 简单的语言检测逻辑
        if 'de' in accept_language.lower():
            return "Zu viele Anfragen. Bitte versuchen Sie es später erneut."
        elif 'en' in accept_language.lower():
            return "Too many requests. Please try again later."
        elif 'ru' in accept_language.lower():
            return "Слишком много запросов. Пожалуйста, попробуйте позже."
        elif 'zh' in accept_language.lower():
            return "提交过于频繁，请稍后再试"
        else:
            # 默认英文
            return "Too many requests. Please try again later."

class AboutViewSet(viewsets.ModelViewSet):
    queryset = About.objects.filter(is_active=True)
    serializer_class = AboutSerializer
    permission_classes = [permissions.AllowAny]


class AdminAboutViewSet(viewsets.ModelViewSet):
    queryset = About.objects.all()
    serializer_class = AboutSerializer
    permission_classes = [permissions.IsAuthenticated, IsContentEditor]

    def get_permissions(self):
        if self.action in {"approve", "reject"}:
            permission_classes = [permissions.IsAuthenticated, IsContentReviewer]
        elif self.action in {"publish", "archive"}:
            permission_classes = [permissions.IsAuthenticated, IsContentPublisher]
        else:
            permission_classes = [permissions.IsAuthenticated, IsContentEditor]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        serializer.save(status='draft', submitted_by=self.request.user)

    @action(detail=True, methods=['post'])
    def submit(self, request, pk=None):
        content = self.get_object()
        submit_for_review(WorkflowContext(content=content, actor=request.user, notes=request.data.get('notes', '')))
        return Response(AboutSerializer(content).data)

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        content = self.get_object()
        approve_content(WorkflowContext(content=content, actor=request.user, notes=request.data.get('notes', '')))
        return Response(AboutSerializer(content).data)

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        content = self.get_object()
        reject_content(WorkflowContext(content=content, actor=request.user, notes=request.data.get('notes', '')))
        return Response(AboutSerializer(content).data)

    @action(detail=True, methods=['post'])
    def publish(self, request, pk=None):
        content = self.get_object()
        publish_content(WorkflowContext(content=content, actor=request.user, notes=request.data.get('notes', '')))
        return Response(AboutSerializer(content).data)

    @action(detail=True, methods=['post'])
    def archive(self, request, pk=None):
        content = self.get_object()
        archive_content(WorkflowContext(content=content, actor=request.user, notes=request.data.get('notes', '')))
        return Response(AboutSerializer(content).data)

class MediaViewSet(viewsets.ModelViewSet):
    queryset = Media.objects.all()
    serializer_class = MediaSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        """根据查询参数过滤媒体文件"""
        queryset = Media.objects.filter(is_public=True)
        
        # 文件类型过滤
        file_type = self.request.query_params.get('file_type')
        if file_type:
            queryset = queryset.filter(file_type=file_type)
        
        # 产品过滤
        product_id = self.request.query_params.get('product')
        if product_id:
            queryset = queryset.filter(product_id=product_id)
        
        # 搜索过滤
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(name__icontains=search)
        
        # 上传者过滤
        uploaded_by = self.request.query_params.get('uploaded_by')
        if uploaded_by:
            queryset = queryset.filter(uploaded_by_id=uploaded_by)
        
        return queryset.order_by('-created_at')
    
    def perform_create(self, serializer):
        """自动设置上传者"""
        serializer.save(uploaded_by=self.request.user)
    
    @action(detail=False, methods=['get'])
    def file_types(self, request):
        """获取可用的文件类型统计"""
        file_types = Media.objects.filter(is_public=True)\
            .values('file_type')\
            .annotate(count=models.Count('id'))
        
        return Response(list(file_types))
    
    @action(detail=False, methods=['get'])
    def check_duplicate(self, request):
        """检查文件名是否重复"""
        filename = request.query_params.get('filename')
        if not filename:
            return Response({'error': '缺少filename参数'}, status=status.HTTP_400_BAD_REQUEST)
        
        exists = Media.objects.filter(name=filename).exists()
        return Response({'exists': exists, 'filename': filename})


class ContactInfoViewSet(viewsets.ModelViewSet):
    queryset = ContactInfo.objects.filter(is_active=True)
    serializer_class = ContactInfoSerializer
    permission_classes = [permissions.AllowAny]


class AdminContactInfoViewSet(viewsets.ModelViewSet):
    queryset = ContactInfo.objects.all()
    serializer_class = ContactInfoSerializer
    permission_classes = [permissions.IsAuthenticated, IsContentEditor]

    def get_permissions(self):
        if self.action in {"approve", "reject"}:
            permission_classes = [permissions.IsAuthenticated, IsContentReviewer]
        elif self.action in {"publish", "archive"}:
            permission_classes = [permissions.IsAuthenticated, IsContentPublisher]
        else:
            permission_classes = [permissions.IsAuthenticated, IsContentEditor]
        return [permission() for permission in permission_classes]

    def perform_create(self, serializer):
        serializer.save(status='draft', submitted_by=self.request.user)

    def perform_update(self, serializer):
        changed_fields = list(serializer.validated_data.keys())
        info = serializer.save()
        if info.status == ContentStatus.PUBLISHED:
            notes = ",".join(changed_fields)
            contact_info_changed(WorkflowContext(content=info, actor=self.request.user, notes=notes))

    @action(detail=True, methods=['post'])
    def submit(self, request, pk=None):
        info = self.get_object()
        submit_for_review(WorkflowContext(content=info, actor=request.user, notes=request.data.get('notes', '')))
        return Response(ContactInfoSerializer(info).data)

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        info = self.get_object()
        approve_content(WorkflowContext(content=info, actor=request.user, notes=request.data.get('notes', '')))
        return Response(ContactInfoSerializer(info).data)

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        info = self.get_object()
        reject_content(WorkflowContext(content=info, actor=request.user, notes=request.data.get('notes', '')))
        return Response(ContactInfoSerializer(info).data)

    @action(detail=True, methods=['post'])
    def publish(self, request, pk=None):
        info = self.get_object()
        publish_context = WorkflowContext(content=info, actor=request.user, notes=request.data.get('notes', ''))
        publish_content(publish_context)
        contact_info_changed(publish_context)
        return Response(ContactInfoSerializer(info).data)

    @action(detail=True, methods=['post'])
    def archive(self, request, pk=None):
        info = self.get_object()
        archive_content(WorkflowContext(content=info, actor=request.user, notes=request.data.get('notes', '')))
        return Response(ContactInfoSerializer(info).data)


class CartViewSet(viewsets.ModelViewSet):
    serializer_class = CartSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = Cart.objects.none()  # 默认空查询集，实际查询在get_queryset中
    
    def get_queryset(self):
        """只返回当前用户的购物车项"""
        return Cart.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        """创建时自动设置用户"""
        serializer.save(user=self.request.user)
    
    @action(detail=False, methods=['post'])
    def sync_from_local(self, request):
        """从本地购物车同步到服务器"""
        local_cart = request.data.get('items', [])
        
        # 清空现有购物车
        Cart.objects.filter(user=request.user).delete()
        
        # 添加本地购物车项
        created_items = []
        for item in local_cart:
            try:
                product = Product.objects.get(id=item['product']['id'])
                cart_item = Cart.objects.create(
                    user=request.user,
                    product=product,
                    quantity=item['quantity'],
                    notes=item.get('notes', '')
                )
                created_items.append(cart_item)
            except Product.DoesNotExist:
                continue
        
        serializer = self.get_serializer(created_items, many=True)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['get'])
    def merge_with_local(self, request):
        """合并服务器购物车和本地购物车"""
        local_items = request.query_params.get('local_items', '[]')
        
        try:
            import json
            local_cart = json.loads(local_items)
        except:
            local_cart = []
        
        # 获取服务器购物车
        server_cart = self.get_queryset()
        
        # 合并逻辑：以服务器为准，添加本地独有的项
        merged_items = list(server_cart)
        
        for local_item in local_cart:
            product_id = local_item['product']['id']
            # 检查服务器是否已有此产品
            if not server_cart.filter(product_id=product_id).exists():
                try:
                    product = Product.objects.get(id=product_id)
                    cart_item = Cart.objects.create(
                        user=request.user,
                        product=product,
                        quantity=local_item['quantity'],
                        notes=local_item.get('notes', '')
                    )
                    merged_items.append(cart_item)
                except Product.DoesNotExist:
                    continue
        
        serializer = self.get_serializer(merged_items, many=True)
        return Response(serializer.data)


class UserMessageViewSet(viewsets.ReadOnlyModelViewSet):
    """用户留言视图集 - 用户只能查看自己的留言"""
    serializer_class = UserMessageSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """只返回当前用户的留言"""
        return Message.objects.filter(user=self.request.user).order_by('-created_at')
    
    @action(detail=False, methods=['get'])
    def unread_count(self, request):
        """获取用户未读留言数量"""
        count = Message.objects.filter(
            user=request.user,
            status='pending'
        ).count()
        return Response({'count': count})

