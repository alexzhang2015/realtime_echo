"""
Pydantic schemas for translation API
"""

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum


class SupportedLanguage(str, Enum):
    """Supported languages"""
    CHINESE = "zh"
    ENGLISH = "en" 
    JAPANESE = "ja"
    KOREAN = "ko"
    SPANISH = "es"
    FRENCH = "fr"


class TranslateRequest(BaseModel):
    """Request schema for text translation"""
    text: str = Field(..., min_length=1, max_length=5000, description="Text to translate")
    source_lang: SupportedLanguage = Field(..., description="Source language code")
    target_lang: SupportedLanguage = Field(..., description="Target language code")
    session_id: Optional[str] = Field(None, description="Session ID for history tracking")
    
    class Config:
        json_schema_extra = {
            "example": {
                "text": "你好，世界！",
                "source_lang": "zh",
                "target_lang": "en",
                "session_id": "session_123"
            }
        }


class TranslateResponse(BaseModel):
    """Response schema for text translation"""
    translated_text: str = Field(..., description="Translated text")
    source_language: SupportedLanguage = Field(..., description="Detected/provided source language")
    target_language: SupportedLanguage = Field(..., description="Target language")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Translation confidence score")
    translation_id: str = Field(..., description="Unique translation ID")
    created_at: datetime = Field(default_factory=datetime.now, description="Translation timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "translated_text": "Hello, world!",
                "source_language": "zh",
                "target_language": "en",
                "confidence": 0.95,
                "translation_id": "trans_123456",
                "created_at": "2024-01-15T10:30:00"
            }
        }


class BatchTranslateRequest(BaseModel):
    """Request schema for batch translation"""
    texts: List[str] = Field(..., min_items=1, max_items=100, description="List of texts to translate")
    source_lang: SupportedLanguage = Field(..., description="Source language code")
    target_lang: SupportedLanguage = Field(..., description="Target language code")
    session_id: Optional[str] = Field(None, description="Session ID for history tracking")


class BatchTranslateResponse(BaseModel):
    """Response schema for batch translation"""
    results: List[TranslateResponse] = Field(..., description="List of translation results")
    batch_id: str = Field(..., description="Unique batch ID")
    created_at: datetime = Field(default_factory=datetime.now, description="Batch timestamp")


class LanguageDetection(BaseModel):
    """Language detection result"""
    language: SupportedLanguage = Field(..., description="Detected language code")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Detection confidence score")


class TranslationHistory(BaseModel):
    """Translation history item"""
    translation_id: str = Field(..., description="Translation ID")
    original_text: str = Field(..., description="Original text")
    translated_text: str = Field(..., description="Translated text")
    source_lang: SupportedLanguage = Field(..., description="Source language")
    target_lang: SupportedLanguage = Field(..., description="Target language")
    confidence: float = Field(..., description="Translation confidence")
    created_at: datetime = Field(..., description="Translation timestamp")


class TranslationFeedback(BaseModel):
    """Translation feedback schema"""
    translation_id: str = Field(..., description="Translation ID")
    rating: int = Field(..., ge=1, le=5, description="Rating from 1-5")
    feedback: Optional[str] = Field(None, max_length=500, description="Optional feedback text")
    user_id: Optional[str] = Field(None, description="User ID (if authenticated)")


class ErrorResponse(BaseModel):
    """Error response schema"""
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: Optional[dict] = Field(None, description="Additional error details")
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "TRANSLATION_FAILED",
                "message": "Unable to translate the provided text",
                "details": {"source_lang": "zh", "target_lang": "en"}
            }
        }