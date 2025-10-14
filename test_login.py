#!/usr/bin/env python3

import requests
import json

if __name__ == "__main__":
    # 测试Django登录API的实际响应
    print("测试Django登录API响应...")

    try:
        response = requests.post(
            'http://localhost:8000/api/users/login/',
            json={"username": "testuser", "password": "testpassword123"},
            headers={'Content-Type': 'application/json'}
        )
        
        print(f"状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")
        print(f"响应内容: {response.text}")
        
        # 检查Set-Cookie头
        if 'set-cookie' in response.headers:
            print(f"Set-Cookie: {response.headers['set-cookie']}")
        
        # 尝试解析JSON
        try:
            data = response.json()
            print(f"JSON解析: {json.dumps(data, indent=2, ensure_ascii=False)}")
        except Exception:
            print("响应不是JSON格式")
            
    except Exception as e:
        print(f"请求错误: {e}")