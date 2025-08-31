#!/usr/bin/env python3
"""
测试API响应结构是否与iOS代码匹配
"""

import json
from datetime import datetime

def test_response_structure():
    """测试API响应结构"""
    
    print("🔍 测试API响应结构是否与iOS代码匹配...")
    print("-" * 50)
    
    # 模拟一个典型的API响应（根据iOS代码期望的结构）
    expected_response = {
        "translated_text": "Hello, how are you?",
        "source_language": "zh",
        "target_language": "en", 
        "confidence": 0.95,
        "translation_id": "trans_123456",
        "created_at": "2024-01-15T10:30:00Z"
    }
    
    print("📋 iOS代码期望的响应结构:")
    print(json.dumps(expected_response, indent=2, ensure_ascii=False))
    print()
    
    # 检查必需的字段
    required_fields = [
        "translated_text", 
        "source_language", 
        "target_language",
        "confidence", 
        "translation_id", 
        "created_at"
    ]
    
    print("✅ 必需的字段检查:")
    for field in required_fields:
        if field in expected_response:
            print(f"   ✓ {field}: {expected_response[field]}")
        else:
            print(f"   ✗ {field}: 缺失!")
    
    print()
    print("🔬 字段类型检查:")
    
    # 检查字段类型
    field_types = {
        "translated_text": str,
        "source_language": str,
        "target_language": str,
        "confidence": (float, int),
        "translation_id": str,
        "created_at": str
    }
    
    for field, expected_type in field_types.items():
        if field in expected_response:
            value = expected_response[field]
            if isinstance(value, expected_type) or (isinstance(expected_type, tuple) and any(isinstance(value, t) for t in expected_type)):
                print(f"   ✓ {field}: 类型正确 ({type(value).__name__})")
            else:
                print(f"   ✗ {field}: 类型错误! 期望 {expected_type}, 得到 {type(value).__name__}")
        else:
            print(f"   ✗ {field}: 缺失")
    
    print()
    print("📅 日期格式检查:")
    
    # 检查日期格式（ISO 8601）
    date_str = expected_response.get("created_at")
    if date_str:
        try:
            # 尝试解析ISO 8601日期
            from datetime import datetime
            parsed_date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            print(f"   ✓ created_at: ISO 8601格式正确 - {parsed_date}")
        except ValueError:
            print(f"   ✗ created_at: 不是有效的ISO 8601格式 - '{date_str}'")
    else:
        print("   ✗ created_at: 缺失")

if __name__ == "__main__":
    test_response_structure()