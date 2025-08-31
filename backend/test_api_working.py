#!/usr/bin/env python3
"""
Working API Test Suite - Tests the functional API endpoints
"""

import asyncio
import httpx
import json
from typing import Dict, Any

class APITester:
    def __init__(self, base_url: str = "http://localhost:8006"):
        self.base_url = base_url
        self.results = []
    
    async def test_endpoint(self, name: str, method: str, endpoint: str, **kwargs):
        """Test a single API endpoint"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.request(method, f"{self.base_url}{endpoint}", **kwargs)
                
                result = {
                    "name": name,
                    "method": method,
                    "endpoint": endpoint,
                    "status": response.status_code,
                    "success": 200 <= response.status_code < 400,
                    "response_time": response.elapsed.total_seconds() if response.elapsed else 0,
                }
                
                if result["success"]:
                    try:
                        data = response.json()
                        result["data"] = data
                        print(f"✅ {name}: {result['status']} ({result['response_time']:.2f}s)")
                        if name == "Translation Test" and "translated_text" in data:
                            print(f"   📝 Translation: {data['translated_text']}")
                        elif name == "Health Check" and "status" in data:
                            print(f"   🏥 Status: {data['status']}")
                        elif name == "Languages List" and isinstance(data, list):
                            print(f"   🌍 Languages: {len(data)} supported")
                    except:
                        result["data"] = response.text
                        print(f"✅ {name}: {result['status']} (non-JSON response)")
                else:
                    result["error"] = response.text
                    print(f"❌ {name}: {result['status']} - {response.text[:100]}")
                
                self.results.append(result)
                return result
                
        except Exception as e:
            result = {
                "name": name,
                "method": method,
                "endpoint": endpoint,
                "status": 0,
                "success": False,
                "error": str(e)
            }
            print(f"💥 {name}: Failed - {str(e)[:100]}")
            self.results.append(result)
            return result
    
    async def run_all_tests(self):
        """Run comprehensive API test suite"""
        print("🚀 Echo Translation API Test Suite")
        print("=" * 50)
        
        # Basic endpoints
        await self.test_endpoint("Health Check", "GET", "/health")
        await self.test_endpoint("Root Endpoint", "GET", "/")
        await self.test_endpoint("Languages List", "GET", "/api/v1/languages/")
        
        # Translation endpoints
        await self.test_endpoint(
            "Translation Test", 
            "POST", 
            "/api/v1/translate/text",
            json={
                "text": "Hello world",
                "source_lang": "en",
                "target_lang": "zh"
            }
        )
        
        await self.test_endpoint(
            "Language Detection", 
            "GET", 
            "/api/v1/translate/detect/你好世界"
        )
        
        # Real-time endpoints
        await self.test_endpoint("Realtime Connections", "GET", "/api/v1/realtime/connections")
        
        # Session endpoints
        await self.test_endpoint(
            "Create Session", 
            "POST", 
            "/api/v1/sessions/",
            json={
                "client_id": "test-client",
                "source_lang": "en",
                "target_lang": "zh"
            }
        )
        
        print("\n" + "=" * 50)
        print("📊 Test Summary")
        print("=" * 50)
        
        passed = sum(1 for r in self.results if r["success"])
        total = len(self.results)
        
        print(f"✅ Passed: {passed}/{total}")
        print(f"❌ Failed: {total - passed}/{total}")
        print(f"📈 Success Rate: {(passed/total)*100:.1f}%")
        
        # Show working endpoints
        working = [r for r in self.results if r["success"]]
        if working:
            print(f"\n🎯 Working Endpoints ({len(working)}):")
            for result in working:
                print(f"   • {result['method']} {result['endpoint']} - {result['name']}")
        
        # Show issues
        issues = [r for r in self.results if not r["success"]]
        if issues:
            print(f"\n⚠️  Issues Found ({len(issues)}):")
            for result in issues:
                print(f"   • {result['method']} {result['endpoint']} - {result.get('error', 'HTTP ' + str(result['status']))}")

async def main():
    tester = APITester()
    await tester.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main())