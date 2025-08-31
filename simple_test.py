#!/usr/bin/env python3
"""
简单的网络连接测试脚本
"""

import socket
import time

def test_network_connection():
    """测试到翻译API服务器的网络连接"""
    
    api_host = "127.0.0.1"
    api_port = 8000
    
    print("🔍 测试网络连接到翻译API服务器...")
    print(f"📍 目标: {api_host}:{api_port}")
    print("-" * 40)
    
    try:
        # 创建socket连接
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)  # 5秒超时
        
        start_time = time.time()
        result = sock.connect_ex((api_host, api_port))
        end_time = time.time()
        
        connection_time = (end_time - start_time) * 1000  # 毫秒
        
        if result == 0:
            print(f"✅ 连接成功! 耗时: {connection_time:.2f}ms")
            print("📡 API服务器正在运行")
        else:
            print(f"❌ 连接失败 - 错误代码: {result}")
            print("💡 可能的原因:")
            print("   - API服务器未启动")
            print("   - 防火墙阻止了连接")
            print("   - 端口8000被其他程序占用")
            
    except socket.error as e:
        print(f"❌ Socket错误: {e}")
    except Exception as e:
        print(f"❌ 未知错误: {e}")
    finally:
        try:
            sock.close()
        except:
            pass

if __name__ == "__main__":
    test_network_connection()