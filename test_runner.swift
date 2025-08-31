#!/usr/bin/env swift

import Foundation
import Combine

// Simple test runner for iOS translation app functionality

print("🧪 Starting Echo Translation App Tests")
print("=====================================")

// Test 1: Basic Network Connectivity
func testNetworkConnectivity() async {
    print("\n📡 Testing network connectivity...")
    
    do {
        let url = URL(string: "http://localhost:8006/health")!
        let (data, response) = try await URLSession.shared.data(from: url)
        
        if let httpResponse = response as? HTTPURLResponse {
            print("✅ Health check returned status: \(httpResponse.statusCode)")
            
            if let responseString = String(data: data, encoding: .utf8) {
                print("📄 Response: \(responseString)")
            }
        }
    } catch {
        print("❌ Network test failed: \(error)")
        print("⚠️ Backend server may not be running on localhost:8006")
    }
}

// Test 2: Translation API Test
func testTranslationAPI() async {
    print("\n🌐 Testing translation API...")
    
    do {
        let url = URL(string: "http://localhost:8006/api/v1/translate/text")!
        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        
        let translateRequest = [
            "text": "Hello, world!",
            "source_lang": "en",
            "target_lang": "zh"
        ]
        
        let jsonData = try JSONSerialization.data(withJSONObject: translateRequest)
        request.httpBody = jsonData
        
        let (data, response) = try await URLSession.shared.data(for: request)
        
        if let httpResponse = response as? HTTPURLResponse {
            print("✅ Translation API returned status: \(httpResponse.statusCode)")
            
            if httpResponse.statusCode == 200 {
                if let responseString = String(data: data, encoding: .utf8) {
                    print("📄 Translation result: \(responseString)")
                }
            } else {
                print("⚠️ Translation API returned non-success status")
            }
        }
    } catch {
        print("❌ Translation API test failed: \(error)")
    }
}

// Test 3: Language Detection Test
func testLanguageDetection() async {
    print("\n🔍 Testing language detection...")
    
    do {
        let testText = "你好世界"
        let encodedText = testText.addingPercentEncoding(withAllowedCharacters: .urlPathAllowed) ?? testText
        let url = URL(string: "http://localhost:8006/api/v1/translate/detect/\(encodedText)")!
        
        let (data, response) = try await URLSession.shared.data(from: url)
        
        if let httpResponse = response as? HTTPURLResponse {
            print("✅ Language detection returned status: \(httpResponse.statusCode)")
            
            if httpResponse.statusCode == 200 {
                if let responseString = String(data: data, encoding: .utf8) {
                    print("📄 Detection result: \(responseString)")
                }
            }
        }
    } catch {
        print("❌ Language detection test failed: \(error)")
    }
}

// Main test execution
func runAllTests() async {
    print("🚀 Running all tests...")
    
    await testNetworkConnectivity()
    await testTranslationAPI() 
    await testLanguageDetection()
    
    print("\n✅ Test execution completed!")
    print("=====================================")
    print("📱 To run iOS UI tests:")
    print("1. Ensure backend server is running on localhost:8006")
    print("2. Open Echo.xcodeproj in Xcode")
    print("3. Run UI Tests from Test Navigator")
    print("4. Or use: xcodebuild test -project Echo.xcodeproj -scheme Echo -destination 'platform=iOS Simulator,name=iPhone 15'")
}

// Run tests
await runAllTests()