"""
Test translation API endpoints
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
from app.schemas.translation import TranslateResponse
from datetime import datetime


class TestTranslationEndpoints:
    """Test translation API endpoints"""
    
    def test_translate_text_success(self, test_client: TestClient, sample_translation_request):
        """Test successful text translation"""
        response = test_client.post(
            "/api/v1/translate/text",
            json=sample_translation_request
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "translated_text" in data
        assert "source_language" in data
        assert "target_language" in data
        assert "confidence" in data
        assert "translation_id" in data
        assert "created_at" in data
        
        assert data["source_language"] == sample_translation_request["source_lang"]
        assert data["target_language"] == sample_translation_request["target_lang"]
        assert isinstance(data["confidence"], float)
        assert 0 <= data["confidence"] <= 1
    
    def test_translate_text_invalid_request(self, test_client: TestClient):
        """Test translation with invalid request data"""
        invalid_requests = [
            {},  # Empty request
            {"text": ""},  # Empty text
            {"text": "hello"},  # Missing languages
            {"text": "hello", "source_lang": "invalid"},  # Invalid source language
            {"text": "hello", "source_lang": "en", "target_lang": "invalid"},  # Invalid target
        ]
        
        for invalid_request in invalid_requests:
            response = test_client.post(
                "/api/v1/translate/text",
                json=invalid_request
            )
            assert response.status_code == 422  # Validation error
    
    def test_translate_text_same_language(self, test_client: TestClient):
        """Test translation when source and target are the same"""
        request_data = {
            "text": "Hello world",
            "source_lang": "en", 
            "target_lang": "en",
            "session_id": "test-session"
        }
        
        response = test_client.post(
            "/api/v1/translate/text",
            json=request_data
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["translated_text"] == request_data["text"]
        assert data["confidence"] == 1.0
    
    def test_translate_text_with_cache(self, test_client: TestClient, sample_translation_request):
        """Test translation with cache hit"""
        # Mock cache to return cached result
        with patch("app.services.cache_service.CacheService.get") as mock_cache_get:
            mock_cache_get.return_value = "Cached translation"
            
            response = test_client.post(
                "/api/v1/translate/text",
                json=sample_translation_request
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["translated_text"] == "Cached translation"
    
    def test_batch_translate_success(self, test_client: TestClient, sample_batch_translation_request):
        """Test successful batch translation"""
        response = test_client.post(
            "/api/v1/translate/batch",
            json=sample_batch_translation_request
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "results" in data
        assert "batch_id" in data
        assert "created_at" in data
        
        results = data["results"]
        assert len(results) == len(sample_batch_translation_request["texts"])
        
        for result in results:
            assert "translated_text" in result
            assert "translation_id" in result
            assert "confidence" in result
    
    def test_batch_translate_empty_list(self, test_client: TestClient):
        """Test batch translation with empty text list"""
        request_data = {
            "texts": [],
            "source_lang": "zh",
            "target_lang": "en"
        }
        
        response = test_client.post(
            "/api/v1/translate/batch",
            json=request_data
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_batch_translate_too_many_texts(self, test_client: TestClient):
        """Test batch translation with too many texts"""
        request_data = {
            "texts": ["text"] * 101,  # More than 100 limit
            "source_lang": "zh",
            "target_lang": "en"
        }
        
        response = test_client.post(
            "/api/v1/translate/batch", 
            json=request_data
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_detect_language_success(self, test_client: TestClient):
        """Test successful language detection"""
        test_text = "你好世界"
        
        response = test_client.get(f"/api/v1/translate/detect/{test_text}")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "detected_language" in data
        assert "confidence" in data
        assert "text_length" in data
        
        assert data["text_length"] == len(test_text)
        assert isinstance(data["confidence"], float)
        assert 0 <= data["confidence"] <= 1
    
    def test_detect_language_with_special_chars(self, test_client: TestClient):
        """Test language detection with special characters"""
        test_text = "Hello, world! 123 @#$"
        
        response = test_client.get(f"/api/v1/translate/detect/{test_text}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["detected_language"] in ["en", "zh", "ja", "ko", "es", "fr"]
    
    def test_get_translation_history_success(self, test_client: TestClient, sample_translation_history):
        """Test getting translation history"""
        session_id = "test-session-123"
        
        # Mock cache service to return history
        with patch("app.services.cache_service.CacheService.get_list") as mock_get_list:
            mock_get_list.return_value = sample_translation_history
            
            response = test_client.get(f"/api/v1/translate/history/{session_id}")
            
            assert response.status_code == 200
            data = response.json()
            
            assert isinstance(data, list)
            assert len(data) == len(sample_translation_history)
            
            for item in data:
                assert "translation_id" in item
                assert "original_text" in item
                assert "translated_text" in item
    
    def test_get_translation_history_with_limit(self, test_client: TestClient):
        """Test getting translation history with limit parameter"""
        session_id = "test-session-123"
        limit = 10
        
        with patch("app.services.cache_service.CacheService.get_list") as mock_get_list:
            mock_get_list.return_value = []
            
            response = test_client.get(f"/api/v1/translate/history/{session_id}?limit={limit}")
            
            assert response.status_code == 200
            mock_get_list.assert_called_once_with(f"history:{session_id}", limit)
    
    def test_clear_translation_history_success(self, test_client: TestClient):
        """Test clearing translation history"""
        session_id = "test-session-123"
        
        response = test_client.delete(f"/api/v1/translate/history/{session_id}")
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "successfully" in data["message"].lower()
    
    def test_submit_feedback_success(self, test_client: TestClient, sample_feedback_request):
        """Test submitting translation feedback"""
        response = test_client.post(
            "/api/v1/translate/feedback",
            json=sample_feedback_request
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "message" in data
        assert "translation_id" in data
        assert data["translation_id"] == sample_feedback_request["translation_id"]
    
    def test_submit_feedback_invalid_rating(self, test_client: TestClient):
        """Test submitting feedback with invalid rating"""
        invalid_feedback = {
            "translation_id": "trans-123",
            "rating": 10,  # Invalid rating (should be 1-5)
            "feedback": "Test feedback"
        }
        
        response = test_client.post(
            "/api/v1/translate/feedback",
            json=invalid_feedback
        )
        
        assert response.status_code == 400
    
    def test_submit_feedback_missing_required_fields(self, test_client: TestClient):
        """Test submitting feedback with missing required fields"""
        incomplete_feedback = {
            "rating": 5
            # Missing translation_id
        }
        
        response = test_client.post(
            "/api/v1/translate/feedback",
            json=incomplete_feedback
        )
        
        assert response.status_code == 422  # Validation error


class TestTranslationErrorHandling:
    """Test translation API error handling"""
    
    def test_translation_service_error(self, test_client: TestClient):
        """Test handling translation service errors"""
        request_data = {
            "text": "Test text",
            "source_lang": "en",
            "target_lang": "zh"
        }
        
        with patch("app.services.translation_service.TranslationService.translate") as mock_translate:
            mock_translate.side_effect = Exception("Translation service error")
            
            response = test_client.post(
                "/api/v1/translate/text",
                json=request_data
            )
            
            assert response.status_code == 500
            data = response.json()
            assert "detail" in data
    
    def test_large_text_handling(self, test_client: TestClient):
        """Test handling very large text input"""
        large_text = "A" * 10000  # Very large text
        
        request_data = {
            "text": large_text,
            "source_lang": "en",
            "target_lang": "zh"
        }
        
        response = test_client.post(
            "/api/v1/translate/text",
            json=request_data
        )
        
        # Should either succeed or fail gracefully
        assert response.status_code in [200, 422, 500]


@pytest.mark.asyncio
class TestAsyncTranslationEndpoints:
    """Test translation endpoints with async client"""
    
    async def test_concurrent_translations(self, async_client):
        """Test multiple concurrent translation requests"""
        import asyncio
        
        requests = [
            {
                "text": f"Test text {i}",
                "source_lang": "en",
                "target_lang": "zh"
            }
            for i in range(5)
        ]
        
        async def make_request(request_data):
            response = await async_client.post(
                "/api/v1/translate/text",
                json=request_data
            )
            return response
        
        # Make concurrent requests
        tasks = [make_request(req) for req in requests]
        responses = await asyncio.gather(*tasks)
        
        # All requests should succeed
        for response in responses:
            assert response.status_code == 200
            data = response.json()
            assert "translated_text" in data
    
    async def test_async_batch_translation(self, async_client, sample_batch_translation_request):
        """Test async batch translation"""
        response = await async_client.post(
            "/api/v1/translate/batch",
            json=sample_batch_translation_request
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["results"]) == len(sample_batch_translation_request["texts"])