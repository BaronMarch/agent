#!/usr/bin/env python3
"""
测试登录错误处理脚本
"""
import requests
import json

BASE_URL = "http://localhost:8000/api"

def test_login_errors():
    """测试各种登录错误场景"""
    
    print("=== 测试登录错误处理 ===\n")
    
    # 测试1: 用户名不存在
    print("1. 测试用户名不存在...")
    try:
        response = requests.post(f"{BASE_URL}/users/login/", 
                               json={"username": "nonexistent_user", "password": "anypassword"})
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
    except Exception as e:
        print(f"错误: {e}")
    print()
    
    # 测试2: 密码错误
    print("2. 测试密码错误...")
    try:
        response = requests.post(f"{BASE_URL}/users/login/", 
                               json={"username": "superadmin", "password": "wrongpassword"})
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
    except Exception as e:
        print(f"错误: {e}")
    print()
    
    # 测试3: 邮箱不存在
    print("3. 测试邮箱不存在...")
    try:
        response = requests.post(f"{BASE_URL}/users/login/", 
                               json={"username": "nonexistent@example.com", "password": "anypassword"})
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
    except Exception as e:
        print(f"错误: {e}")
    print()
    
    print("=== 测试完成 ===")

if __name__ == "__main__":
    test_login_errors()