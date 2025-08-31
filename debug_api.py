#!/usr/bin/env python3
"""
调试API请求，模拟各种失败场景
"""

import http.server
import socketserver
import json
import threading
import time

class TestAPIHandler(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path == "/api/v1/translate/text":
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                request_data = json.loads(post_data.decode('utf-8'))
                text = request_data.get('text', '')
                
                print(f"📨 收到翻译请求: '{text}'")
                
                # 模拟不同的响应场景
                if "fail" in text.lower():
                    # 模拟服务器错误
                    self.send_response(500)
                    self.send_header('Content-type', 'application/json')
                    self.end_headers()
                    response = {
                        "error": "Internal Server Error",
                        "message": "Something went wrong on the server"
                    }
                    self.wfile.write(json.dumps(response).encode())
                    print("💥 返回500错误响应")
                    
                elif "timeout" in text.lower():
                    # 模拟超时
                    time.sleep(10)  # 10秒延迟
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.end_headers()
                    response = {
                        "translated_text": "This should timeout",
                        "source_language": "en",
                        "target_language": "zh",
                        "confidence": 0.9,
                        "translation_id": "test_timeout",
                        "created_at": "2024-01-15T10:30:00Z"
                    }
                    self.wfile.write(json.dumps(response).encode())
                    print("⏰ 返回超时响应")
                    
                else:
                    # 正常响应
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.end_headers()
                    response = {
                        "translated_text": f"Translated: {text}",
                        "source_language": "zh",
                        "target_language": "en",
                        "confidence": 0.95,
                        "translation_id": "test_123",
                        "created_at": "2024-01-15T10:30:00Z"
                    }
                    self.wfile.write(json.dumps(response).encode())
                    print("✅ 返回正常响应")
                    
            except Exception as e:
                self.send_response(400)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                response = {"error": str(e)}
                self.wfile.write(json.dumps(response).encode())
                print(f"❌ 请求处理错误: {e}")
        else:
            self.send_response(404)
            self.end_headers()

def start_test_server():
    """启动测试API服务器"""
    PORT = 8001
    
    with socketserver.TCPServer(("", PORT), TestAPIHandler) as httpd:
        print(f"🚀 启动测试API服务器在端口 {PORT}")
        print("📝 测试端点: POST /api/v1/translate/text")
        print("🔧 测试场景:")
        print("   - 包含 'fail' 的文本: 返回500错误")
        print("   - 包含 'timeout' 的文本: 10秒延迟")
        print("   - 其他文本: 正常响应")
        print("-" * 50)
        
        httpd.serve_forever()

if __name__ == "__main__":
    start_test_server()