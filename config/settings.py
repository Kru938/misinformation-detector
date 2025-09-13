"""
Application settings configuration.
"""

from functools import lru_cache
from typing import Optional
from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    """Application settings."""
    
    # Application
    app_name: str = Field(default="Misinformation Detector", env="APP_NAME")
    app_version: str = Field(default="0.1.0", env="APP_VERSION")
    debug: bool = Field(default=False, env="DEBUG")
    host: str = Field(default="0.0.0.0", env="HOST")
    port: int = Field(default=8000, env="PORT")
    
    # Security
    secret_key: str = Field(default="your-secret-key-change-in-production", env="SECRET_KEY")
    algorithm: str = Field(default="HS256", env="ALGORITHM")
    access_token_expire_minutes: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    
    # Google Cloud
    google_cloud_project: str = Field(env="GOOGLE_CLOUD_PROJECT")
    google_application_credentials: Optional[str] = Field(default=None, env="GOOGLE_APPLICATION_CREDENTIALS")
    google_cloud_region: str = Field(default="us-central1", env="GOOGLE_CLOUD_REGION")
    
    # Vertex AI
    vertex_ai_project: Optional[str] = Field(default=None, env="VERTEX_AI_PROJECT")
    vertex_ai_location: str = Field(default="us-central1", env="VERTEX_AI_LOCATION")
    
    # API Keys
    openai_api_key: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    news_api_key: Optional[str] = Field(default=None, env="NEWS_API_KEY")
    
    # Database
    firestore_project_id: Optional[str] = Field(default=None, env="FIRESTORE_PROJECT_ID")
    redis_url: str = Field(default="redis://localhost:6379", env="REDIS_URL")
    
    # Logging
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_format: str = Field(default="json", env="LOG_FORMAT")
    
    # External Services
    fact_check_api_url: str = Field(
        default="https://factchecktools.googleapis.com/v1alpha1", 
        env="FACT_CHECK_API_URL"
    )
    webhook_secret: Optional[str] = Field(default=None, env="WEBHOOK_SECRET")
    
    # Feature Flags
    enable_image_analysis: bool = Field(default=True, env="ENABLE_IMAGE_ANALYSIS")
    enable_video_analysis: bool = Field(default=False, env="ENABLE_VIDEO_ANALYSIS")
    enable_community_reporting: bool = Field(default=True, env="ENABLE_COMMUNITY_REPORTING")
    enable_real_time_detection: bool = Field(default=True, env="ENABLE_REAL_TIME_DETECTION")
    
    # Rate Limiting
    rate_limit_per_minute: int = Field(default=100, env="RATE_LIMIT_PER_MINUTE")
    rate_limit_per_hour: int = Field(default=1000, env="RATE_LIMIT_PER_HOUR")
    
    # Cache
    cache_ttl: int = Field(default=3600, env="CACHE_TTL")  # 1 hour
    cache_max_size: int = Field(default=1000, env="CACHE_MAX_SIZE")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()