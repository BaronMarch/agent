#!/usr/bin/env python3

import requests
import json

# 测试session认证
session = requests.Session()

print("1. 尝试登录...")
try:
    login_response = session.post(
        'http://localhost:8000/api/users/login/',
        json={"username": "testuser", "password": "testpassword123"},
        headers={'Content-Type': 'application/json'}
    )
    print(f"登录状态: {login_response.status_code}")
    print(f"登录响应: {login_response.text}")
    
    # 检查cookie
    print(f"Session Cookie: {session.cookies.get_dict()}")
    
except Exception as e:
    print(f"登录错误: {e}")

print("\n2. 尝试获取用户信息...")
try:
    user_response = session.get('http://localhost:8000/api/users/me/')
    print(f"用户信息状态: {user_response.status_code}")
    print(f"用户信息: {user_response.text}")
    
except Exception as e:
    print(f"用户信息错误: {e}")