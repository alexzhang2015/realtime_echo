"""
Test application configuration
"""

import pytest
import os
from unittest.mock import patch
from pydantic import ValidationError

from app.core.config import (
    Settings, 
    DevelopmentSettings,
    ProductionSettings, 
    TestingSettings,
    get_settings
)


class TestSettings:
    """Test base settings class"""
    
    def test_default_settings(self):
        """Test default settings values"""
        settings = Settings()
        
        assert settings.app_name == "Echo Translation API"
        assert settings.app_version == "1.0.0"
        assert settings.environment == "development"
        assert settings.host == "0.0.0.0"
        assert settings.port == 8000
        assert settings.log_level == "info"
        assert settings.allowed_origins == ["*"]
    
    def test_environment_variables_override(self):
        """Test environment variables override defaults"""
        env_vars = {
            "ENVIRONMENT": "production",
            "HOST": "127.0.0.1", 
            "PORT": "9000",
            "LOG_LEVEL": "debug",
            "ALLOWED_ORIGINS": "https://example.com,https://app.com"
        }
        
        with patch.dict(os.environ, env_vars):
            settings = Settings()
            
            assert settings.environment == "production"
            assert settings.host == "127.0.0.1"
            assert settings.port == 9000
            assert settings.log_level == "debug"
            assert settings.allowed_origins == ["https://example.com", "https://app.com"]
    
    def test_invalid_environment_validation(self):
        """Test invalid environment validation"""
        with pytest.raises(ValidationError) as exc_info:
            Settings(environment="invalid")
        
        assert "Environment must be one of" in str(exc_info.value)
    
    def test_invalid_log_level_validation(self):
        """Test invalid log level validation"""
        with pytest.raises(ValidationError) as exc_info:
            Settings(log_level="invalid")
        
        assert "Log level must be one of" in str(exc_info.value)
    
    def test_cors_origins_string_parsing(self):
        """Test CORS origins string parsing"""
        settings = Settings(allowed_origins="http://localhost:3000,https://app.com")
        
        assert settings.allowed_origins == ["http://localhost:3000", "https://app.com"]
    
    def test_environment_properties(self):
        """Test environment helper properties"""
        dev_settings = Settings(environment="development")
        prod_settings = Settings(environment="production")
        test_settings = Settings(environment="testing")
        
        assert dev_settings.is_development is True
        assert dev_settings.is_production is False
        assert dev_settings.is_testing is False
        
        assert prod_settings.is_development is False
        assert prod_settings.is_production is True
        assert prod_settings.is_testing is False
        
        assert test_settings.is_development is False
        assert test_settings.is_production is False
        assert test_settings.is_testing is True


class TestDevelopmentSettings:
    """Test development-specific settings"""
    
    def test_development_defaults(self):
        """Test development settings defaults"""
        settings = DevelopmentSettings()
        
        assert settings.debug is True
        assert settings.log_level == "debug"
        assert settings.database_echo is True
        assert settings.allowed_origins == ["*"]


class TestProductionSettings:
    """Test production-specific settings"""
    
    def test_production_defaults(self):
        """Test production settings defaults"""
        settings = ProductionSettings()
        
        assert settings.debug is False
        assert settings.log_level == "info"
        assert settings.database_echo is False
    
    def test_production_secret_key_validation(self):
        """Test production requires proper secret key"""
        with pytest.raises(ValidationError) as exc_info:
            ProductionSettings(secret_key="your-secret-key-change-this-in-production")
        
        assert "SECRET_KEY must be set for production" in str(exc_info.value)
    
    def test_production_cors_validation(self):
        """Test production doesn't allow wildcard CORS"""
        with pytest.raises(ValidationError) as exc_info:
            ProductionSettings(allowed_origins=["*"])
        
        assert "Wildcard CORS origins not allowed in production" in str(exc_info.value)
    
    def test_production_valid_settings(self):
        """Test valid production settings"""
        settings = ProductionSettings(
            secret_key="secure-secret-key-123",
            allowed_origins=["https://app.com", "https://api.app.com"]
        )
        
        assert settings.secret_key == "secure-secret-key-123"
        assert "https://app.com" in settings.allowed_origins


class TestTestingSettings:
    """Test testing-specific settings"""
    
    def test_testing_defaults(self):
        """Test testing settings defaults"""
        settings = TestingSettings()
        
        assert settings.environment == "testing"
        assert "test" in settings.database_url
        assert "1" in settings.redis_url  # Redis DB 1 for testing
        assert settings.translation_provider == "mock"


class TestGetSettings:
    """Test settings factory function"""
    
    def test_get_development_settings(self):
        """Test getting development settings"""
        with patch.dict(os.environ, {"ENVIRONMENT": "development"}):
            settings = get_settings()
            
            assert isinstance(settings, DevelopmentSettings)
            assert settings.debug is True
    
    def test_get_production_settings(self):
        """Test getting production settings"""
        env_vars = {
            "ENVIRONMENT": "production",
            "SECRET_KEY": "secure-production-key",
            "ALLOWED_ORIGINS": "https://app.com"
        }
        
        with patch.dict(os.environ, env_vars):
            settings = get_settings()
            
            assert isinstance(settings, ProductionSettings)
            assert settings.debug is False
    
    def test_get_testing_settings(self):
        """Test getting testing settings"""
        with patch.dict(os.environ, {"ENVIRONMENT": "testing"}):
            settings = get_settings()
            
            assert isinstance(settings, TestingSettings)
            assert settings.environment == "testing"
    
    def test_get_staging_settings(self):
        """Test getting staging settings (uses base Settings)"""
        with patch.dict(os.environ, {"ENVIRONMENT": "staging"}):
            settings = get_settings()
            
            assert isinstance(settings, Settings)
            assert settings.environment == "staging"
    
    def test_get_settings_caching(self):
        """Test settings are cached"""
        settings1 = get_settings()
        settings2 = get_settings()
        
        # Should be the same instance due to lru_cache
        assert settings1 is settings2
    
    def test_database_configuration(self):
        """Test database URL configuration"""
        settings = Settings()
        
        assert "postgresql://" in settings.database_url
        assert isinstance(settings.database_echo, bool)
    
    def test_redis_configuration(self):
        """Test Redis URL configuration"""
        settings = Settings()
        
        assert "redis://" in settings.redis_url
        assert isinstance(settings.cache_ttl, int)
        assert settings.cache_ttl > 0
    
    def test_translation_service_configuration(self):
        """Test translation service configuration"""
        settings = Settings()
        
        assert settings.translation_provider in ["mock", "google", "azure"]
        assert isinstance(settings.google_translate_api_key, (str, type(None)))
    
    def test_rate_limiting_configuration(self):
        """Test rate limiting configuration"""
        settings = Settings()
        
        assert isinstance(settings.rate_limit_requests, int)
        assert isinstance(settings.rate_limit_window, int)
        assert settings.rate_limit_requests > 0
        assert settings.rate_limit_window > 0
    
    def test_security_configuration(self):
        """Test security configuration"""
        settings = Settings()
        
        assert isinstance(settings.secret_key, str)
        assert len(settings.secret_key) > 0
        assert isinstance(settings.access_token_expire_minutes, int)
    
    def test_monitoring_configuration(self):
        """Test monitoring configuration"""
        settings = Settings()
        
        assert isinstance(settings.enable_metrics, bool)
        assert isinstance(settings.sentry_dsn, (str, type(None)))


class TestSettingsValidation:
    """Test settings validation"""
    
    def test_port_validation(self):
        """Test port number validation"""
        # Valid ports
        settings = Settings(port=8080)
        assert settings.port == 8080
        
        settings = Settings(port=3000)
        assert settings.port == 3000
    
    def test_url_validation(self):
        """Test URL format validation"""
        # Test database URL
        settings = Settings(database_url="postgresql://user:pass@host:5432/db")
        assert settings.database_url.startswith("postgresql://")
        
        # Test Redis URL
        settings = Settings(redis_url="redis://localhost:6379/0")
        assert settings.redis_url.startswith("redis://")
    
    def test_environment_case_insensitive(self):
        """Test environment values are case insensitive"""
        settings = Settings(environment="DEVELOPMENT")
        assert settings.environment == "DEVELOPMENT"
        
        settings = Settings(environment="Production") 
        assert settings.environment == "Production"