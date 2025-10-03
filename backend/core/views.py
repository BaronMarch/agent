from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.contrib.auth import authenticate, login, logout
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from .models import User
from .serializers import UserSerializer, UserCreateSerializer

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer
        return UserSerializer
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def register(self, request):
        # 临时禁用CSRF检查
        request._dont_enforce_csrf_checks = True
        
        serializer = UserCreateSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({
                'message': 'User created successfully',
                'user': UserSerializer(user).data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def login(self, request):
        # 临时禁用CSRF检查
        request._dont_enforce_csrf_checks = True
        
        username_or_email = request.data.get('username')
        password = request.data.get('password')
        
        # 验证必填字段
        if not username_or_email:
            return Response({'error': '用户名或邮箱不能为空'}, status=status.HTTP_400_BAD_REQUEST)
        if not password:
            return Response({'error': '密码不能为空'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 支持用户名或邮箱登录
        if '@' in username_or_email:
            # 如果是邮箱，查找用户
            try:
                user = User.objects.get(email=username_or_email)
                user = authenticate(username=user.username, password=password)
            except User.DoesNotExist:
                user = None
        else:
            # 如果是用户名，直接认证
            user = authenticate(username=username_or_email, password=password)
        
        if user:
            # 建立会话
            login(request, user)
            return Response({
                'message': 'Login successful',
                'user': UserSerializer(user).data
            })
        
        # 区分不同的登录失败原因
        if '@' in username_or_email:
            # 邮箱登录失败
            try:
                User.objects.get(email=username_or_email)
                # 邮箱存在但密码错误
                return Response({'error': '密码错误'}, status=status.HTTP_401_UNAUTHORIZED)
            except User.DoesNotExist:
                # 邮箱不存在
                return Response({'error': '邮箱不存在'}, status=status.HTTP_401_UNAUTHORIZED)
        else:
            # 用户名登录失败
            try:
                User.objects.get(username=username_or_email)
                # 用户名存在但密码错误
                return Response({'error': '密码错误'}, status=status.HTTP_401_UNAUTHORIZED)
            except User.DoesNotExist:
                # 用户名不存在
                return Response({'error': '用户名不存在'}, status=status.HTTP_401_UNAUTHORIZED)
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    @csrf_exempt
    def logout(self, request):
        # 退出登录，清除session
        logout(request)
        return Response({'message': 'Logout successful'})
    
    @action(detail=False, methods=['patch'], url_path='update-profile')
    def update_profile(self, request):
        """更新用户配置信息"""
        user = request.user
        
        # 只允许更新特定的字段
        allowed_fields = ['first_name', 'last_name', 'phone', 'company']
        update_data = {}
        
        for field in allowed_fields:
            if field in request.data:
                update_data[field] = request.data[field]
        
        # 验证数据
        serializer = UserSerializer(user, data=update_data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Profile updated successfully',
                'user': serializer.data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['patch'], url_path='update-username', permission_classes=[permissions.IsAuthenticated])
    @csrf_exempt
    def update_username(self, request):
        """更新用户名（一年只能修改一次）"""
        user = request.user
        
        # 检查是否可以修改用户名
        if not user.can_modify_username():
            next_date = user.get_next_username_modification_date()
            return Response({
                'error': f'用户名一年只能修改一次，下次可修改时间：{next_date.strftime("%Y-%m-%d")}'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        new_username = request.data.get('username')
        if not new_username:
            return Response({'error': '新用户名不能为空'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 检查用户名是否已存在
        if User.objects.filter(username=new_username).exists():
            return Response({'error': '用户名已存在'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 更新用户名
        user.username = new_username
        user.username_last_modified = timezone.now()
        user.save()
        
        return Response({
            'message': '用户名修改成功',
            'user': UserSerializer(user).data
        })
