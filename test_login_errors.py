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
    response = requests.post(f"{BASE_URL}/users/login/", 
                           json={"username": "nonexistent_user", "password": "anypassword"})
    print(f"状态码: {response.status_code}")
    try:
        print(f"响应: {response.json()}")
    except:
        print(f"响应内容: {response.text}")
    print()
    
    # 测试2: 密码错误
    print("2. 测试密码错误...")
    response = requests.post(f"{BASE_URL}/users/login/", 
                           json={"username": "superadmin", "password": "wrongpassword"})
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    print()
    
    # 测试3: 邮箱不存在
    print("3. 测试邮箱不存在...")
    response = requests.post(f"{BASE_URL}/users/login/", 
                           json={"username": "nonexistent@example.com", "password": "anypassword"})
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    print()
    
    # 测试4: 缺少用户名
    print("4. 测试缺少用户名...")
    response = requests.post(f"{BASE_URL}/users/login/", 
                           json={"password": "anypassword"})
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    print()
    
    # 测试5: 缺少密码
    print("5. 测试缺少密码...")
    response = requests.post(f"{BASE_URL}/users/login/", 
                           json={"username": "superadmin"})
    print(f"状态码: {response.status_code}")
    print(f"响应: {response.json()}")
    print()
    
    print("=== 测试完成 ===")

if __name__ == "__main__":
    test_login_errors()