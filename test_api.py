#!/usr/bin/env python3
"""
模拟实时翻译API请求测试脚本
用于分析iOS实时翻译失败的原因
"""

import requests
import json
import time
from datetime import datetime

def test_translation_api():
    # API配置 - 与iOS应用相同的配置
    base_url = "http://127.0.0.1:8000/api/v1/"
    endpoint = "translate/text"
    
    # 测试数据 - 模拟实时语音识别的文本片段
    test_texts = [
        "你好",
        "你好，我",
        "你好，我是",
        "你好，我是Alex",
        "今天天气很好",
        "这个会议很重要"
    ]
    
    print("🔍 开始测试实时翻译API...")
    print(f"📡 API地址: {base_url}{endpoint}")
    print("-" * 50)
    
    for i, text in enumerate(test_texts):
        # 构建请求体 - 与iOS应用相同的结构
        payload = {
            "text": text,
            "source_lang": "zh",
            "target_lang": "en",
            "session_id": "test-session-123"
        }
        
        print(f"📤 请求 #{i+1}: '{text}' -> 英文")
        
        try:
            # 发送请求
            start_time = time.time()
            response = requests.post(
                f"{base_url}{endpoint}",
                json=payload,
                headers={
                    "Content-Type": "application/json",
                    "Accept": "application/json"
                },
                timeout=5  # 5秒超时
            )
            end_time = time.time()
            
            # 分析响应
            response_time = (end_time - start_time) * 1000  # 毫秒
            
            print(f"   ⏱️  响应时间: {response_time:.2f}ms")
            print(f"   📋 状态码: {response.status_code}")
            
            if response.status_code == 200:
                try:
                    result = response.json()
                    translated_text = result.get('translated_text', 'N/A')
                    confidence = result.get('confidence', 0)
                    print(f"   ✅ 翻译成功: '{translated_text}'")
                    print(f"   🎯 置信度: {confidence}")
                except json.JSONDecodeError:
                    print(f"   ❌ JSON解析失败: {response.text}")
            else:
                print(f"   ❌ 请求失败: {response.status_code}")
                print(f"   📄 响应内容: {response.text}")
                
                # 尝试解析错误信息
                try:
                    error_data = response.json()
                    print(f"   🐛 错误信息: {error_data}")
                except:
                    pass
                    
        except requests.exceptions.ConnectionError:
            print(f"   🔌 连接失败 - API服务器可能未运行")
        except requests.exceptions.Timeout:
            print(f"   ⏰ 请求超时 - 服务器响应太慢")
        except requests.exceptions.RequestException as e:
            print(f"   ❗ 请求异常: {e}")
        
        print("-" * 30)
        time.sleep(0.5)  # 模拟实时请求间隔

if __name__ == "__main__":
    test_translation_api()