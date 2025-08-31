"""
Test configuration and fixtures
"""

import asyncio
import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from httpx import AsyncClient
import os
from unittest.mock import AsyncMock, MagicMock
from typing import AsyncGenerator, Generator

# Set test environment
os.environ["ENVIRONMENT"] = "testing"

from main import create_app
from app.core.config import get_settings
from app.services.translation_service import TranslationService, MockTranslationProvider
from app.services.cache_service import CacheService


@pytest.fixture(scope="session")
def event_loop():
    """Create an event loop for the test session"""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def test_settings():
    """Test settings"""
    return get_settings()


@pytest.fixture
def mock_translation_service():
    """Mock translation service"""
    service = TranslationService()
    service.provider = MockTranslationProvider()
    return service


@pytest.fixture
def mock_cache_service():
    """Mock cache service"""
    cache_service = MagicMock(spec=CacheService)
    cache_service.get = AsyncMock(return_value=None)
    cache_service.set = AsyncMock(return_value=True)
    cache_service.delete = AsyncMock(return_value=True)
    cache_service.get_list = AsyncMock(return_value=[])
    return cache_service


@pytest.fixture
def app_with_mocks(mock_translation_service, mock_cache_service):
    """FastAPI app with mocked services"""
    app = create_app()
    
    # Override dependencies
    app.state.translation_service = mock_translation_service
    app.state.cache_service = mock_cache_service
    
    return app


@pytest.fixture
def test_client(app_with_mocks) -> Generator[TestClient, None, None]:
    """Synchronous test client"""
    with TestClient(app_with_mocks) as client:
        yield client


@pytest_asyncio.fixture
async def async_client(app_with_mocks) -> AsyncGenerator[AsyncClient, None]:
    """Asynchronous test client"""
    async with AsyncClient(app=app_with_mocks, base_url="http://testserver") as client:
        yield client


# Test data fixtures
@pytest.fixture
def sample_translation_request():
    """Sample translation request data"""
    return {
        "text": "你好世界",
        "source_lang": "zh",
        "target_lang": "en",
        "session_id": "test-session-123"
    }


@pytest.fixture
def sample_batch_translation_request():
    """Sample batch translation request data"""
    return {
        "texts": ["你好", "世界", "测试"],
        "source_lang": "zh", 
        "target_lang": "en",
        "session_id": "test-session-123"
    }


@pytest.fixture
def sample_translation_response():
    """Sample translation response data"""
    return {
        "translated_text": "Hello world",
        "source_language": "zh",
        "target_language": "en", 
        "confidence": 0.95,
        "translation_id": "trans-123",
        "created_at": "2024-01-15T10:30:00Z"
    }


@pytest.fixture
def sample_language_detection_response():
    """Sample language detection response"""
    return {
        "detected_language": "zh",
        "confidence": 0.95,
        "text_length": 4
    }


@pytest.fixture
def sample_translation_history():
    """Sample translation history"""
    return [
        {
            "translation_id": "trans-1",
            "original_text": "你好",
            "translated_text": "Hello",
            "source_lang": "zh",
            "target_lang": "en",
            "confidence": 0.95,
            "created_at": "2024-01-15T10:30:00Z"
        },
        {
            "translation_id": "trans-2", 
            "original_text": "世界",
            "translated_text": "World",
            "source_lang": "zh",
            "target_lang": "en", 
            "confidence": 0.92,
            "created_at": "2024-01-15T10:31:00Z"
        }
    ]


@pytest.fixture
def sample_feedback_request():
    """Sample feedback request"""
    return {
        "translation_id": "trans-123",
        "rating": 5,
        "feedback": "Perfect translation!",
        "user_id": "user-456"
    }