"""FastAPI dependencies"""

from fastapi import Depends, Request
from app.services.translation_service import TranslationService
from app.services.cache_service import CacheService


def get_translation_service(request: Request) -> TranslationService:
    """Get translation service from app state"""
    return request.app.state.translation_service


def get_cache_service(request: Request) -> CacheService:
    """Get cache service from app state"""
    return request.app.state.cache_service