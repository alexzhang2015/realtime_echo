"""
Test translation service
"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from app.services.translation_service import (
    TranslationService,
    OpenAIChatProvider,
    OpenAIChatClient, 
    MockTranslationProvider
)
from app.schemas.translation import SupportedLanguage, TranslateResponse, LanguageDetection


class TestMockTranslationProvider:
    """Test mock translation provider"""
    
    @pytest.mark.asyncio
    async def test_mock_translate_known_phrase(self):
        """Test translation of known phrase"""
        provider = MockTranslationProvider()
        
        result = await provider.translate("你说你说，好吧。", "zh", "en")
        
        assert result == "You say it. All right."
    
    @pytest.mark.asyncio
    async def test_mock_translate_unknown_phrase(self):
        """Test translation of unknown phrase"""
        provider = MockTranslationProvider()
        
        result = await provider.translate("未知短语", "zh", "en")
        
        assert "[EN]" in result
        assert "未知短语" in result
    
    @pytest.mark.asyncio
    async def test_mock_translate_reverse(self):
        """Test reverse translation"""
        provider = MockTranslationProvider()
        
        result = await provider.translate("Hello, how are you?", "en", "zh")
        
        assert result == "你好，你好吗？"
    
    @pytest.mark.asyncio
    async def test_mock_detect_chinese(self):
        """Test detection of Chinese text"""
        provider = MockTranslationProvider()
        
        result = await provider.detect_language("你好世界")
        
        assert result.language == "zh"
        assert result.confidence >= 0.9
    
    @pytest.mark.asyncio
    async def test_mock_detect_japanese(self):
        """Test detection of Japanese text"""
        provider = MockTranslationProvider()
        
        result = await provider.detect_language("こんにちは")
        
        assert result.language == "ja"
        assert result.confidence >= 0.9
    
    @pytest.mark.asyncio
    async def test_mock_detect_korean(self):
        """Test detection of Korean text"""
        provider = MockTranslationProvider()
        
        result = await provider.detect_language("안녕하세요")
        
        assert result.language == "ko"
        assert result.confidence >= 0.9
    
    @pytest.mark.asyncio
    async def test_mock_detect_english_default(self):
        """Test detection defaults to English"""
        provider = MockTranslationProvider()
        
        result = await provider.detect_language("Hello world")
        
        assert result.language == "en"
        assert result.confidence >= 0.8


class TestOpenAIChatClient:
    """Test OpenAI Chat API client"""
    
    def test_client_initialization(self):
        """Test client initialization"""
        client = OpenAIChatClient("fake-api-key")
        
        assert client.api_key == "fake-api-key"
        assert client.model == "gpt-4o-realtime-preview-2024-12-17"
        assert "wss://api.openai.com/v1/realtime" in client.url
        assert client.websocket is None
        assert isinstance(client.session_id, str)
    
    def test_client_with_custom_model(self):
        """Test client with custom model"""
        client = OpenAIRealtimeClient("fake-api-key", "custom-model")
        
        assert client.model == "custom-model"
        assert "model=custom-model" in client.url
    
    def test_event_handler_registration(self):
        """Test event handler registration"""
        client = OpenAIChatClient("fake-api-key")
        
        def mock_handler(event):
            pass
        
        client.on("test.event", mock_handler)
        assert "test.event" in client.handlers
        assert client.handlers["test.event"] == mock_handler


class TestOpenAIChatProvider:
    """Test OpenAI Chat API translation provider"""
    
    def test_provider_initialization(self):
        """Test provider initialization"""
        provider = OpenAIChatProvider("fake-api-key")
        
        assert provider.api_key == "fake-api-key"
        # Client is created on demand, not during initialization
        assert provider._response_future is None
        assert provider._response_text == ""
    
    @pytest.mark.asyncio
    async def test_openai_translate_mock_mode(self):
        """Test OpenAI translate in mock mode (no real API call)"""
        provider = OpenAIChatProvider("fake-api-key")
        
        # Mock the connect method to fail, forcing fallback behavior
        with patch.object(provider.client, 'connect', return_value=False):
            result = await provider.translate("Hello", "en", "zh")
            
            # Should return error message when connection fails
            assert "[Translation error]" in result or "Hello" in result
    
    @pytest.mark.asyncio
    async def test_openai_detect_language(self):
        """Test language detection with OpenAI provider"""
        provider = OpenAIChatProvider("fake-api-key")
        
        # Test Chinese detection
        result = await provider.detect_language("你好世界")
        assert result.language == "zh"
        assert result.confidence == 0.95
        
        # Test Japanese detection
        result = await provider.detect_language("こんにちは")
        assert result.language == "ja"
        assert result.confidence == 0.95
        
        # Test English detection
        result = await provider.detect_language("Hello world")
        assert result.language == "en"
        assert result.confidence == 0.8


class TestTranslationService:
    """Test translation service"""
    
    def test_initialization_with_mock_provider(self):
        """Test service initializes with mock provider"""
        service = TranslationService()
        
        assert isinstance(service.provider, MockTranslationProvider)
    
    def test_initialization_with_openai_api_key(self):
        """Test service initializes with OpenAI provider when API key exists"""
        with patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'}), \
             patch('app.core.config.get_settings') as mock_settings:
            
            mock_settings.return_value.translation_provider = "openai"
            service = TranslationService()
            
            assert isinstance(service.provider, OpenAIChatProvider)
    
    @pytest.mark.asyncio
    async def test_translate_success(self):
        """Test successful translation"""
        service = TranslationService()
        
        result = await service.translate(
            "你好", 
            SupportedLanguage.CHINESE,
            SupportedLanguage.ENGLISH
        )
        
        assert isinstance(result, TranslateResponse)
        assert result.source_language == SupportedLanguage.CHINESE
        assert result.target_language == SupportedLanguage.ENGLISH
        assert result.translated_text is not None
        assert result.translation_id is not None
        assert 0 <= result.confidence <= 1
    
    @pytest.mark.asyncio
    async def test_translate_same_language(self):
        """Test translation when source and target are same"""
        service = TranslationService()
        
        result = await service.translate(
            "Hello world",
            SupportedLanguage.ENGLISH,
            SupportedLanguage.ENGLISH  
        )
        
        assert result.translated_text == "Hello world"
        assert result.confidence == 1.0
    
    @pytest.mark.asyncio
    async def test_detect_language_success(self):
        """Test successful language detection"""
        service = TranslationService()
        
        result = await service.detect_language("你好世界")
        
        assert isinstance(result, LanguageDetection)
        assert result.language in [lang.value for lang in SupportedLanguage]
        assert 0 <= result.confidence <= 1
    
    def test_get_supported_languages(self):
        """Test getting supported languages list"""
        service = TranslationService()
        
        languages = service.get_supported_languages()
        
        assert isinstance(languages, list)
        assert len(languages) > 0
        assert all(isinstance(lang, str) for lang in languages)
        assert "en" in languages
        assert "zh" in languages
    
    @pytest.mark.asyncio
    async def test_translation_error_handling(self):
        """Test translation error handling"""
        service = TranslationService()
        
        # Mock provider to raise exception
        service.provider.translate = AsyncMock(side_effect=Exception("Provider error"))
        
        with pytest.raises(Exception):
            await service.translate(
                "test",
                SupportedLanguage.ENGLISH,
                SupportedLanguage.CHINESE
            )
    
    @pytest.mark.asyncio
    async def test_language_detection_error_handling(self):
        """Test language detection error handling"""
        service = TranslationService()
        
        # Mock provider to raise exception
        service.provider.detect_language = AsyncMock(side_effect=Exception("Detection error"))
        
        with pytest.raises(Exception):
            await service.detect_language("test text")
    
    @pytest.mark.asyncio
    async def test_create_realtime_session_mock_provider(self):
        """Test creating realtime session with mock provider"""
        service = TranslationService()
        
        # Mock provider doesn't support realtime sessions
        result = await service.create_realtime_session("test-session", "zh", "en")
        assert result is False
    
    @pytest.mark.asyncio
    async def test_create_realtime_session_openai_provider(self):
        """Test creating realtime session with OpenAI provider"""
        with patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'}), \
             patch('app.core.config.get_settings') as mock_settings:
            
            mock_settings.return_value.translation_provider = "openai"
            service = TranslationService()
            
            # Mock the client connection
            with patch.object(service.provider, 'api_key', 'test-key'), \
                 patch('app.services.translation_service.OpenAIChatClient') as mock_client_class:
                
                mock_client = AsyncMock()
                mock_client.connect.return_value = True
                mock_client.configure_session.return_value = None
                mock_client_class.return_value = mock_client
                
                result = await service.create_realtime_session("test-session", "zh", "en")
                
                # Should succeed with mocked client
                assert result is True
                assert "test-session" in service.realtime_sessions
    
    @pytest.mark.asyncio
    async def test_close_realtime_session(self):
        """Test closing realtime session"""
        service = TranslationService()
        
        # Add mock session
        mock_client = AsyncMock()
        service.realtime_sessions["test-session"] = mock_client
        
        await service.close_realtime_session("test-session")
        
        mock_client.disconnect.assert_called_once()
        assert "test-session" not in service.realtime_sessions
    
    @pytest.mark.asyncio
    async def test_send_audio_to_session(self):
        """Test sending audio to realtime session"""
        service = TranslationService()
        
        # Add mock session
        mock_client = AsyncMock()
        service.realtime_sessions["test-session"] = mock_client
        
        audio_data = b"fake-audio-data"
        await service.send_audio_to_session("test-session", audio_data)
        
        mock_client.send_audio.assert_called_once_with(audio_data)
    
    @pytest.mark.asyncio
    async def test_send_audio_to_nonexistent_session(self):
        """Test sending audio to non-existent session"""
        service = TranslationService()
        
        with pytest.raises(ValueError, match="Real-time session not found"):
            await service.send_audio_to_session("nonexistent-session", b"audio")


@pytest.mark.asyncio
class TestTranslationProviderIntegration:
    """Integration tests for translation providers"""
    
    async def test_mock_provider_full_workflow(self):
        """Test complete workflow with mock provider"""
        provider = MockTranslationProvider()
        
        # Test detection
        detection = await provider.detect_language("你好世界")
        assert detection.language == "zh"
        
        # Test translation 
        translation = await provider.translate("你好世界", "zh", "en")
        assert isinstance(translation, str)
        assert len(translation) > 0
    
    async def test_multiple_language_pairs(self):
        """Test translation between multiple language pairs"""
        provider = MockTranslationProvider()
        
        test_cases = [
            ("Hello", "en", "zh"),
            ("こんにちは", "ja", "en"),
            ("Bonjour", "fr", "en"),
            ("Hola", "es", "en"),
            ("안녕하세요", "ko", "en"),
        ]
        
        for text, source, target in test_cases:
            result = await provider.translate(text, source, target)
            assert isinstance(result, str)
            assert len(result) > 0
    
    async def test_empty_text_handling(self):
        """Test handling of empty text"""
        provider = MockTranslationProvider()
        
        result = await provider.translate("", "en", "zh")
        assert isinstance(result, str)
        
        detection = await provider.detect_language("")
        assert isinstance(detection, LanguageDetection)
    
    async def test_openai_provider_error_handling(self):
        """Test OpenAI provider error handling"""
        provider = OpenAIChatProvider("fake-key")
        
        # Test that translation errors are properly raised
        with pytest.raises(Exception):
            await provider.translate("test", "en", "zh")
        
        # Test heuristic fallback for language detection
        result = await provider._heuristic_detect("你好")
        assert result.language == "zh"
        assert result.confidence == 0.95