from rest_framework import serializers
from .models import User

class UserSerializer(serializers.ModelSerializer):
    can_modify_username = serializers.SerializerMethodField()
    next_username_modification_date = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'role', 'phone', 'company', 'avatar', 'email_verified', 'date_joined', 'username_last_modified', 'can_modify_username', 'next_username_modification_date']
        read_only_fields = ['id', 'date_joined', 'email_verified', 'username_last_modified', 'can_modify_username', 'next_username_modification_date']
    
    def get_can_modify_username(self, obj):
        return obj.can_modify_username()
    
    def get_next_username_modification_date(self, obj):
        next_date = obj.get_next_username_modification_date()
        return next_date.strftime("%Y-%m-%d") if next_date else None

class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'first_name', 'last_name', 'phone', 'company']
    
    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()
        return user