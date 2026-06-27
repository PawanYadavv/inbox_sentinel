"""
Configuration management for Inbox Sentinel.
Loads settings from .env file using Pydantic.
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from .env file."""

    # Database
    database_url: str = "postgresql://user:password@localhost:5432/inbox_sentinel"

    # Qdrant Vector Database
    qdrant_url: str = "http://localhost:6333"
    qdrant_collection_name: str = "email_embeddings"
    qdrant_vector_size: int = 1536

    # OpenAI API
    openai_api_key: str

    # Gmail OAuth
    gmail_client_id: str
    gmail_client_secret: str
    gmail_redirect_uri: str = "http://localhost:8000/auth/callback"

    # Ntfy Notifications
    ntfy_topic: str
    ntfy_server_url: str = "https://ntfy.sh"

    # Application Settings
    app_env: str = "development"
    app_debug: bool = True
    poll_interval_seconds: int = 300  # Poll Gmail every 5 minutes
    notification_advance_hours: int = 24  # Notify 24 hours before deadline

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    Caching ensures settings are loaded only once.
    """
    return Settings()
