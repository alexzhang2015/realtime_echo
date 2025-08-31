#!/usr/bin/env python3
"""
Example usage of the OpenAI Realtime Translation Service
"""

import asyncio
import json
import os
from app.services.translation_service import TranslationService, OpenAIRealtimeProvider
from app.schemas.translation import SupportedLanguage

async def test_basic_translation():
    """Test basic text translation functionality"""
    print("🧪 Testing basic translation functionality...")
    
    service = TranslationService()
    
    # Test text translation
    result = await service.translate(
        text="你好世界",
        source_lang=SupportedLanguage.CHINESE,
        target_lang=SupportedLanguage.ENGLISH
    )
    
    print(f"✅ Translation result: {result.translated_text}")
    print(f"   Confidence: {result.confidence}")
    print(f"   Translation ID: {result.translation_id}")
    
    # Test language detection
    detection = await service.detect_language("你好世界")
    print(f"✅ Language detection: {detection.language} (confidence: {detection.confidence})")


async def test_openai_provider():
    """Test OpenAI provider if API key is available"""
    openai_api_key = os.getenv("OPENAI_API_KEY")
    
    if not openai_api_key:
        print("⚠️  OPENAI_API_KEY not set, skipping OpenAI tests")
        return
    
    print("🤖 Testing OpenAI Realtime provider...")
    
    provider = OpenAIRealtimeProvider(openai_api_key)
    
    try:
        # Test simple translation (this will try to connect to OpenAI)
        result = await provider.translate("Hello world", "en", "zh")
        print(f"✅ OpenAI translation: {result}")
    except Exception as e:
        print(f"❌ OpenAI translation failed: {e}")
        print("   This is expected in development without proper OpenAI access")


def test_supported_languages():
    """Test supported languages"""
    print("🌍 Testing supported languages...")
    
    service = TranslationService()
    languages = service.get_supported_languages()
    
    print(f"✅ Supported languages: {languages}")
    
    # Test all language enum values
    for lang in SupportedLanguage:
        print(f"   - {lang.value}: {lang.name}")


async def simulate_realtime_session():
    """Simulate a real-time translation session"""
    print("📡 Simulating real-time translation session...")
    
    service = TranslationService()
    
    # Test session creation (will fail with mock provider but show the flow)
    session_id = "test-session-123"
    success = await service.create_realtime_session(session_id, "zh", "en")
    
    if success:
        print("✅ Real-time session created successfully")
        
        try:
            # Test audio sending (mock data)
            audio_data = b"fake-audio-data-for-testing"
            await service.send_audio_to_session(session_id, audio_data)
            print("✅ Audio data sent to session")
        except Exception as e:
            print(f"❌ Audio sending failed: {e}")
        
        # Close session
        await service.close_realtime_session(session_id)
        print("✅ Real-time session closed")
    else:
        print("⚠️  Real-time session creation failed (expected with mock provider)")


async def main():
    """Run all tests"""
    print("🚀 Echo Translation Service - Example Usage\n")
    
    # Test basic functionality
    await test_basic_translation()
    print()
    
    # Test supported languages
    test_supported_languages()
    print()
    
    # Test OpenAI provider if available
    await test_openai_provider()
    print()
    
    # Test real-time session simulation
    await simulate_realtime_session()
    print()
    
    print("✨ All tests completed!")


if __name__ == "__main__":
    asyncio.run(main())