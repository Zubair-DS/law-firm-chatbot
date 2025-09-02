"""
Core configuration management for the law firm chatbot.
"""

import os
from pathlib import Path
from typing import List, Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with validation."""
    
    # Application Configuration
    app_name: str = Field(default="Law Firm Chatbot", env="APP_NAME")
    app_version: str = Field(default="1.0.0", env="APP_VERSION")
    environment: str = Field(default="development", env="ENVIRONMENT")
    debug: bool = Field(default=False, env="DEBUG")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    # Azure Configuration
    azure_resource_group: str = Field(..., env="AZURE_RESOURCE_GROUP")
    azure_location: str = Field(default="eastus", env="AZURE_LOCATION")
    
    # API Configuration
    api_key: str = Field(default="law-firm-api-key-2024", env="API_KEY")
    secret_key: str = Field(default="your-secret-key", env="SECRET_KEY")
    access_token_expire_minutes: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    allowed_origins: str = Field(default="http://localhost:3000,http://localhost:8000", env="ALLOWED_ORIGINS")
    
    # Database Configuration
    database_url: str = Field(default="sqlite:///./law_firm_chatbot.db", env="DATABASE_URL")
    
    # JWT Configuration
    jwt_secret_key: str = Field(default="your-super-secret-jwt-key", env="JWT_SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", env="JWT_ALGORITHM")
    jwt_expire_minutes: int = Field(default=60, env="JWT_EXPIRE_MINUTES")
    
    # Rate Limiting
    rate_limit_requests: int = Field(default=100, env="RATE_LIMIT_REQUESTS")
    rate_limit_window: int = Field(default=60, env="RATE_LIMIT_WINDOW")
    
    # File Upload Configuration
    max_file_size_mb: int = Field(default=50, env="MAX_FILE_SIZE_MB")
    max_document_size_mb: int = Field(default=50, env="MAX_DOCUMENT_SIZE_MB")
    supported_file_types: str = Field(default=".pdf,.docx,.doc,.txt", env="SUPPORTED_FILE_TYPES")
    allowed_file_types: str = Field(default="pdf,doc,docx", env="ALLOWED_FILE_TYPES")
    
    # Text Processing Configuration
    chunk_size: int = Field(default=800, env="CHUNK_SIZE")
    chunk_overlap: int = Field(default=100, env="CHUNK_OVERLAP")
    max_chunk_size: int = Field(default=1000, env="MAX_CHUNK_SIZE")
    
    # Azure Blob Storage Configuration
    azure_storage_account_name: str = Field(..., env="AZURE_STORAGE_ACCOUNT_NAME")
    azure_storage_account_key: str = Field(..., env="AZURE_STORAGE_ACCOUNT_KEY")
    azure_storage_connection_string: str = Field(..., env="AZURE_STORAGE_CONNECTION_STRING")
    azure_blob_container_name: str = Field(default="documents", env="AZURE_BLOB_CONTAINER_NAME")
    
    # Azure OpenAI Configuration
    azure_openai_endpoint: str = Field(..., env="AZURE_OPENAI_ENDPOINT")
    azure_openai_api_key: str = Field(..., env="AZURE_OPENAI_API_KEY")
    azure_openai_api_version: str = Field(default="2024-02-01", env="AZURE_OPENAI_API_VERSION")
    azure_openai_embedding_model: str = Field(default="text-embedding-3-small", env="AZURE_OPENAI_EMBEDDING_MODEL")
    azure_openai_embedding_deployment: str = Field(default="text-embedding-3-small", env="AZURE_OPENAI_EMBEDDING_DEPLOYMENT")
    
    # Azure OpenAI Chat Configuration
    azure_openai_chat_model: str = Field(default="gpt-4-turbo", env="AZURE_OPENAI_CHAT_MODEL")
    azure_openai_chat_deployment: str = Field(default="gpt-4.1-mini", env="AZURE_OPENAI_CHAT_DEPLOYMENT")
    
    # Chat Parameters
    chat_max_tokens: int = Field(default=4000, env="CHAT_MAX_TOKENS")
    chat_temperature: float = Field(default=0.7, env="CHAT_TEMPERATURE")
    chat_top_p: float = Field(default=0.95, env="CHAT_TOP_P")
    chat_frequency_penalty: float = Field(default=0.0, env="CHAT_FREQUENCY_PENALTY")
    chat_presence_penalty: float = Field(default=0.0, env="CHAT_PRESENCE_PENALTY")
    chat_max_response_tokens: int = Field(default=1500, env="CHAT_MAX_RESPONSE_TOKENS")
    
    # Azure Cognitive Search Configuration
    azure_search_endpoint: str = Field(..., env="AZURE_SEARCH_ENDPOINT")
    azure_search_admin_key: str = Field(..., env="AZURE_SEARCH_ADMIN_KEY")
    azure_search_service_name: str = Field(..., env="AZURE_SEARCH_SERVICE_NAME")
    azure_search_index_name: str = Field(default="law-firm-documents", env="AZURE_SEARCH_INDEX_NAME")
    
    # Azure Speech Services
    azure_speech_key: str = Field(..., env="AZURE_SPEECH_KEY")
    azure_speech_region: str = Field(default="eastus", env="AZURE_SPEECH_REGION")
    azure_speech_endpoint: str = Field(default="https://eastus.api.cognitive.microsoft.com/", env="AZURE_SPEECH_ENDPOINT")
    
    # Voice Configuration
    speech_recognition_language: str = Field(default="en-US", env="SPEECH_RECOGNITION_LANGUAGE")
    speech_synthesis_voice: str = Field(default="en-US-JennyNeural", env="SPEECH_SYNTHESIS_VOICE")
    audio_input_format: str = Field(default="wav", env="AUDIO_INPUT_FORMAT")
    audio_output_format: str = Field(default="wav", env="AUDIO_OUTPUT_FORMAT")
    speech_timeout_seconds: int = Field(default=30, env="SPEECH_TIMEOUT_SECONDS")
    enable_voice_activity_detection: bool = Field(default=True, env="ENABLE_VOICE_ACTIVITY_DETECTION")
    
    # Legal Voice Features
    enable_legal_vocabulary: bool = Field(default=True, env="ENABLE_LEGAL_VOCABULARY")
    legal_disclaimer_enabled: bool = Field(default=True, env="LEGAL_DISCLAIMER_ENABLED")
    professional_voice_mode: bool = Field(default=True, env="PROFESSIONAL_VOICE_MODE")
    citation_pronunciation_enhanced: bool = Field(default=True, env="CITATION_PRONUNCIATION_ENHANCED")
    
    @field_validator("allowed_file_types")
    @classmethod
    def validate_file_types(cls, v):
        """Validate and convert file types to list."""
        if isinstance(v, str):
            return [ext.strip().lower() for ext in v.split(",")]
        return v
    
    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v):
        """Validate log level."""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if v.upper() not in valid_levels:
            raise ValueError(f"Log level must be one of: {valid_levels}")
        return v.upper()
    
    @field_validator("max_file_size_mb")
    @classmethod
    def validate_max_file_size(cls, v):
        """Validate max file size."""
        if v <= 0:
            raise ValueError("Max file size must be positive")
        if v > 100:
            raise ValueError("Max file size cannot exceed 100MB")
        return v
    
    @property
    def max_file_size_bytes(self) -> int:
        """Get max file size in bytes."""
        return self.max_file_size_mb * 1024 * 1024
    
    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.environment.lower() == "development"
    
    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.environment.lower() == "production"
    
    class Config:
        """Pydantic configuration."""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "allow"  # Allow extra fields from .env


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Dependency to get settings instance."""
    return settings
