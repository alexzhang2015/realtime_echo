"""
Translation service implementation using OpenAI Chat API
Supports text translation with high accuracy and reliability
"""

import logging
import asyncio
import os
from typing import Optional, Dict, Any, List
from uuid import uuid4
from datetime import datetime
import httpx

from app.schemas.translation import (
    TranslateResponse,
    LanguageDetection, 
    SupportedLanguage
)
from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class OpenAIChatClient:
    """OpenAI Chat API client for text translation"""
    
    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        self.api_key = api_key
        self.model = model
        self.base_url = "https://api.openai.com/v1"
        self.client = httpx.AsyncClient(timeout=30.0)
        
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.client.aclose()
    
    async def translate_text(self, text: str, source_lang: str, target_lang: str) -> str:
        """Translate text using OpenAI Chat API"""
        lang_map = {
            "zh": "Chinese",
            "en": "English", 
            "ja": "Japanese",
            "ko": "Korean",
            "es": "Spanish",
            "fr": "French"
        }
        
        source_language = lang_map.get(source_lang, "English")
        target_language = lang_map.get(target_lang, "Chinese")
        
        messages = [
            {
                "role": "system",
                "content": f"You are a professional translator. Translate text from {source_language} to {target_language} accurately while preserving the original meaning, tone, and context. For meeting scenarios, handle business terminology appropriately. Return only the translation without explanations."
            },
            {
                "role": "user",
                "content": text
            }
        ]
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.3,
            "max_tokens": 1000
        }
        
        try:
            response = await self.client.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload
            )
            response.raise_for_status()
            
            data = response.json()
            return data["choices"][0]["message"]["content"].strip()
            
        except httpx.HTTPStatusError as e:
            logger.error(f"OpenAI API error: {e.response.status_code} - {e.response.text}")
            raise Exception(f"Translation API error: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Translation request failed: {e}")
            raise Exception(f"Translation failed: {str(e)}")
    
    async def detect_language(self, text: str) -> str:
        """Detect language using OpenAI Chat API"""
        messages = [
            {
                "role": "system",
                "content": "You are a language detection expert. Analyze the given text and return only the ISO 639-1 language code (e.g., 'en', 'zh', 'ja', 'ko', 'fr', 'es'). Return only the 2-letter code, nothing else."
            },
            {
                "role": "user",
                "content": text
            }
        ]
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.1,
            "max_tokens": 10
        }
        
        try:
            response = await self.client.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload
            )
            response.raise_for_status()
            
            data = response.json()
            detected_lang = data["choices"][0]["message"]["content"].strip().lower()
            
            # Validate response is a proper language code
            valid_codes = ["en", "zh", "ja", "ko", "fr", "es"]
            if detected_lang in valid_codes:
                return detected_lang
            else:
                # Fallback to heuristic detection
                return self._heuristic_detect_language(text)
                
        except Exception as e:
            logger.error(f"Language detection failed: {e}")
            # Fallback to heuristic detection
            return self._heuristic_detect_language(text)
    
    def _heuristic_detect_language(self, text: str) -> str:
        """Fallback heuristic language detection"""
        if any(ord(char) > 0x4e00 and ord(char) < 0x9fff for char in text):
            return "zh"
        elif any(ord(char) > 0x3040 and ord(char) < 0x309f for char in text):
            return "ja"
        elif any(ord(char) > 0xac00 and ord(char) < 0xd7af for char in text):
            return "ko"
        else:
            return "en"


class TranslationProvider:
    """Base class for translation providers"""
    
    async def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        raise NotImplementedError
    
    async def detect_language(self, text: str) -> LanguageDetection:
        raise NotImplementedError


class OpenAIChatProvider(TranslationProvider):
    """OpenAI Chat API translation provider"""
    
    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        self.api_key = api_key
        self.model = model
    
    async def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        """Translate text using OpenAI Chat API"""
        try:
            async with OpenAIChatClient(self.api_key, self.model) as client:
                return await client.translate_text(text, source_lang, target_lang)
        except Exception as e:
            logger.error(f"Translation error: {e}")
            raise
    
    async def detect_language(self, text: str) -> LanguageDetection:
        """Detect language using OpenAI Chat API"""
        try:
            async with OpenAIChatClient(self.api_key, self.model) as client:
                detected_lang = await client.detect_language(text)
                confidence = 0.95 if detected_lang != "en" else 0.8
                return LanguageDetection(language=detected_lang, confidence=confidence)
        except Exception as e:
            logger.error(f"Language detection error: {e}")
            # Fallback to heuristic detection
            return self._heuristic_detect(text)
    
    def _heuristic_detect(self, text: str) -> LanguageDetection:
        """Fallback heuristic language detection"""
        if any(ord(char) > 0x4e00 and ord(char) < 0x9fff for char in text):
            return LanguageDetection(language="zh", confidence=0.95)
        elif any(ord(char) > 0x3040 and ord(char) < 0x309f for char in text):
            return LanguageDetection(language="ja", confidence=0.95)
        elif any(ord(char) > 0xac00 and ord(char) < 0xd7af for char in text):
            return LanguageDetection(language="ko", confidence=0.95)
        else:
            return LanguageDetection(language="en", confidence=0.8)


class MockTranslationProvider(TranslationProvider):
    """Mock provider for development/testing"""
    
    # Enhanced mock translations for better testing
    MOCK_TRANSLATIONS = {
        ("你说你说，好吧。", "zh", "en"): "You say it. All right.",
        ("你好世界", "zh", "en"): "Hello world",
        ("Hello, how are you?", "en", "zh"): "你好，你好吗？",
        ("Good morning everyone", "en", "zh"): "大家早上好",
        ("Let's start the meeting", "en", "zh"): "我们开始会议吧",
        ("Thank you for your time", "en", "zh"): "谢谢大家的时间",
        ("こんにちは", "ja", "en"): "Hello",
        ("おはようございます", "ja", "en"): "Good morning",
        ("Bonjour", "fr", "en"): "Hello",
        ("Bonjour tout le monde", "fr", "en"): "Hello everyone",
        ("Hola", "es", "en"): "Hello",
        ("Buenos días", "es", "en"): "Good morning",
        ("안녕하세요", "ko", "en"): "Hello",
        ("안녕하세요 여러분", "ko", "en"): "Hello everyone",
    }
    
    async def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        """Mock translation for development"""
        await asyncio.sleep(0.1)  # Simulate API delay
        
        # Check for exact match first
        key = (text, source_lang, target_lang)
        if key in self.MOCK_TRANSLATIONS:
            return self.MOCK_TRANSLATIONS[key]
        
        # Generate contextual mock translation
        if source_lang == "zh" and target_lang == "en":
            return f"[EN] {text}"
        elif source_lang == "en" and target_lang == "zh":
            return f"[中文] {text}"
        elif source_lang == "ja" and target_lang == "en":
            return f"[EN] {text}"
        elif source_lang == "ko" and target_lang == "en":
            return f"[EN] {text}"
        elif source_lang == "fr" and target_lang == "en":
            return f"[EN] {text}"
        elif source_lang == "es" and target_lang == "en":
            return f"[EN] {text}"
        else:
            return f"[{target_lang.upper()}] {text}"
    
    async def detect_language(self, text: str) -> LanguageDetection:
        """Mock language detection"""
        await asyncio.sleep(0.05)  # Simulate API delay
        
        # Simple heuristics for mock detection
        if any(ord(char) > 0x4e00 and ord(char) < 0x9fff for char in text):
            return LanguageDetection(language="zh", confidence=0.95)
        elif any(ord(char) > 0x3040 and ord(char) < 0x309f for char in text):
            return LanguageDetection(language="ja", confidence=0.95)
        elif any(ord(char) > 0xac00 and ord(char) < 0xd7af for char in text):
            return LanguageDetection(language="ko", confidence=0.95)
        else:
            return LanguageDetection(language="en", confidence=0.8)


class TranslationService:
    """Main translation service that manages providers"""
    
    def __init__(self):
        self.provider = self._initialize_provider()
    
    def _initialize_provider(self) -> TranslationProvider:
        """Initialize translation provider based on configuration"""
        if settings.openai_api_key and settings.translation_provider == "openai":
            logger.info("Using OpenAI Chat translation provider")
            return OpenAIChatProvider(settings.openai_api_key)
        else:
            logger.info("Using Mock translation provider (development mode)")
            return MockTranslationProvider()
    
    async def translate(
        self,
        text: str,
        source_lang: SupportedLanguage,
        target_lang: SupportedLanguage
    ) -> TranslateResponse:
        """Translate text and return response"""
        try:
            if source_lang == target_lang:
                # No translation needed
                translated_text = text
                confidence = 1.0
            else:
                translated_text = await self.provider.translate(
                    text, source_lang.value, target_lang.value
                )
                confidence = 0.95  # Default confidence for successful translations
            
            return TranslateResponse(
                translated_text=translated_text,
                source_language=source_lang,
                target_language=target_lang,
                confidence=confidence,
                translation_id=str(uuid4()),
                created_at=datetime.now()
            )
            
        except Exception as e:
            logger.error(f"Translation failed: {str(e)}")
            raise
    
    async def detect_language(self, text: str) -> LanguageDetection:
        """Detect the language of given text"""
        try:
            return await self.provider.detect_language(text)
        except Exception as e:
            logger.error(f"Language detection failed: {str(e)}")
            raise
    
    async def translate_batch(self, texts: List[str], source_lang: str, target_lang: str) -> List[str]:
        """Translate multiple texts in batch"""
        try:
            results = []
            for text in texts:
                result = await self.provider.translate(text, source_lang, target_lang)
                results.append(result)
            return results
        except Exception as e:
            logger.error(f"Batch translation failed: {str(e)}")
            raise
    
    def get_supported_languages(self) -> List[str]:
        """Get list of supported language codes"""
        return [lang.value for lang in SupportedLanguage]