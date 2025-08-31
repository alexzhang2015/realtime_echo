"""
Application configuration using Pydantic Settings
"""

from functools import lru_cache
from typing import List, Optional
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings
import os
from pathlib import Path


class Settings(BaseSettings):
    """Application settings with environment variable support"""
    
    # App Info
    app_name: str = "Echo Translation API"
    app_version: str = "1.0.0"
    environment: str = Field(default="development", env="ENVIRONMENT")
    debug: bool = Field(default=False, env="DEBUG")
    
    # Server Configuration
    host: str = Field(default="0.0.0.0", env="HOST")
    port: int = Field(default=8000, env="PORT")
    log_level: str = Field(default="info", env="LOG_LEVEL")
    
    # CORS Settings
    allowed_origins: List[str] = Field(
        default=["*"], 
        env="ALLOWED_ORIGINS"
    )
    
    # Database Configuration  
    database_url: str = Field(
        default="postgresql+asyncpg://echo:echo@localhost:5432/echo_dev",
        env="DATABASE_URL"
    )
    database_echo: bool = Field(default=False, env="DATABASE_ECHO")
    
    # Redis Configuration
    redis_url: str = Field(
        default="redis://localhost:6379/0",
        env="REDIS_URL"
    )
    cache_ttl: int = Field(default=3600, env="CACHE_TTL")  # 1 hour
    
    # Translation Service Configuration
    translation_provider: str = Field(default="mock", env="TRANSLATION_PROVIDER")
    openai_api_key: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    google_translate_api_key: Optional[str] = Field(default=None, env="GOOGLE_TRANSLATE_API_KEY")
    azure_cognitive_key: Optional[str] = Field(default=None, env="AZURE_COGNITIVE_KEY")
    azure_cognitive_region: Optional[str] = Field(default=None, env="AZURE_COGNITIVE_REGION")
    
    # Rate Limiting
    rate_limit_requests: int = Field(default=100, env="RATE_LIMIT_REQUESTS")
    rate_limit_window: int = Field(default=60, env="RATE_LIMIT_WINDOW")  # seconds
    
    # Security
    secret_key: str = Field(
        default="your-secret-key-change-this-in-production",
        env="SECRET_KEY"
    )
    access_token_expire_minutes: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    
    # Monitoring
    enable_metrics: bool = Field(default=True, env="ENABLE_METRICS")
    sentry_dsn: Optional[str] = Field(default=None, env="SENTRY_DSN")
    
    # Proxy Configuration (optional)
    http_proxy: Optional[str] = Field(default=None, env="HTTP_PROXY")
    https_proxy: Optional[str] = Field(default=None, env="HTTPS_PROXY")
    all_proxy: Optional[str] = Field(default=None, env="ALL_PROXY")
    
    @field_validator('allowed_origins', mode='before')
    @classmethod
    def parse_cors_origins(cls, v):
        """Parse CORS origins from string or list"""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v
    
    @field_validator('environment')
    @classmethod
    def validate_environment(cls, v):
        """Validate environment values"""
        valid_envs = ['development', 'testing', 'staging', 'production']
        if v not in valid_envs:
            raise ValueError(f'Environment must be one of: {valid_envs}')
        return v
    
    @field_validator('log_level')
    @classmethod
    def validate_log_level(cls, v):
        """Validate log level values"""
        valid_levels = ['debug', 'info', 'warning', 'error', 'critical']
        if v.lower() not in valid_levels:
            raise ValueError(f'Log level must be one of: {valid_levels}')
        return v.lower()
    
    @property
    def is_development(self) -> bool:
        """Check if running in development mode"""
        return self.environment == 'development'
    
    @property
    def is_production(self) -> bool:
        """Check if running in production mode"""
        return self.environment == 'production'
    
    @property
    def is_testing(self) -> bool:
        """Check if running in testing mode"""
        return self.environment == 'testing'

    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "allow"  # Allow extra fields for flexibility


class DevelopmentSettings(Settings):
    """Development-specific settings"""
    debug: bool = True
    log_level: str = "debug"
    database_echo: bool = True
    allowed_origins: List[str] = ["*"]


class ProductionSettings(Settings):
    """Production-specific settings"""
    debug: bool = False
    log_level: str = "info"
    database_echo: bool = False
    
    @field_validator('secret_key')
    @classmethod
    def validate_secret_key(cls, v):
        """Ensure secret key is set for production"""
        if v == "your-secret-key-change-this-in-production":
            raise ValueError("SECRET_KEY must be set for production")
        return v
    
    @field_validator('allowed_origins')
    @classmethod
    def validate_cors_origins(cls, v):
        """Validate CORS origins for production"""
        if "*" in v:
            raise ValueError("Wildcard CORS origins not allowed in production")
        return v


class TestingSettings(Settings):
    """Testing-specific settings"""
    environment: str = "testing"
    database_url: str = "mock://test"
    redis_url: str = "redis://localhost:6379/1"
    translation_provider: str = "mock"


@lru_cache()
def get_settings() -> Settings:
    """Get application settings with caching"""
    environment = os.getenv("ENVIRONMENT", "development").lower()
    
    settings_map = {
        "development": DevelopmentSettings,
        "production": ProductionSettings,
        "testing": TestingSettings,
        "staging": Settings,
    }
    
    settings_class = settings_map.get(environment, Settings)
    return settings_class()


# Create global settings instance
settings = get_settings()