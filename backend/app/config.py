"""
Application configuration
Loads settings from environment variables
"""
from pydantic_settings import BaseSettings
from typing import List
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    APP_NAME: str = "RackStack API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Database
    # Для разработки используем SQLite, для продакшена - PostgreSQL
    DATABASE_URL: str = "sqlite:///./rackstack.db"
    
    # S3 Storage
    S3_BUCKET_NAME: str = "rackstack-files"
    S3_ENDPOINT_URL: str = "https://s3.amazonaws.com"
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_REGION: str = "us-east-1"
    
    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"
    
    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ]
    
    # Auth
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # File Storage
    UPLOAD_DIR: str = "data/temp"
    OUTPUT_DIR: str = "data/out"
    MEDIA_DIR: str = "media/generated_images"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()


# Global settings instance
settings = get_settings()

