"""
Unit tests for configuration management.
"""

import os
import pytest
from pydantic import ValidationError

from app.core.config import Settings


class TestSettings:
    """Test cases for settings configuration."""
    
    def test_default_settings(self, mock_env_vars):
        """Test settings with default values."""
        settings = Settings()
        
        assert settings.app_name == "Law Firm Chatbot API"
        assert settings.app_version == "1.0.0"
        assert settings.environment == "testing"
        assert settings.chunk_size == 800
        assert settings.chunk_overlap == 100
    
    def test_required_settings(self, mock_env_vars):
        """Test that required settings are properly validated."""
        settings = Settings()
        
        # Required Azure settings should be present
        assert settings.azure_storage_account_name == "teststorage"
        assert settings.azure_openai_endpoint.startswith("https://")
        assert settings.api_key == "testapi"
    
    def test_file_size_validation(self, mock_env_vars):
        """Test file size validation."""
        # Test valid file size
        os.environ["MAX_FILE_SIZE_MB"] = "25"
        settings = Settings()
        assert settings.max_file_size_mb == 25
        
        # Test invalid file size (too large)
        with pytest.raises(ValidationError):
            os.environ["MAX_FILE_SIZE_MB"] = "150"
            Settings()
        
        # Test invalid file size (negative)
        with pytest.raises(ValidationError):
            os.environ["MAX_FILE_SIZE_MB"] = "-5"
            Settings()
    
    def test_log_level_validation(self, mock_env_vars):
        """Test log level validation."""
        # Test valid log level
        os.environ["LOG_LEVEL"] = "DEBUG"
        settings = Settings()
        assert settings.log_level == "DEBUG"
        
        # Test invalid log level
        with pytest.raises(ValidationError):
            os.environ["LOG_LEVEL"] = "INVALID"
            Settings()
    
    def test_allowed_file_types(self, mock_env_vars):
        """Test file types configuration."""
        os.environ["ALLOWED_FILE_TYPES"] = "pdf,docx,txt"
        settings = Settings()
        
        assert isinstance(settings.allowed_file_types, list)
        assert "pdf" in settings.allowed_file_types
        assert "docx" in settings.allowed_file_types
        assert "txt" in settings.allowed_file_types
    
    def test_max_file_size_bytes_property(self, mock_env_vars):
        """Test max file size bytes calculation."""
        os.environ["MAX_FILE_SIZE_MB"] = "10"
        settings = Settings()
        
        assert settings.max_file_size_bytes == 10 * 1024 * 1024
    
    def test_environment_properties(self, mock_env_vars):
        """Test environment detection properties."""
        # Test development environment
        os.environ["ENVIRONMENT"] = "development"
        settings = Settings()
        assert settings.is_development is True
        assert settings.is_production is False
        
        # Test production environment
        os.environ["ENVIRONMENT"] = "production"
        settings = Settings()
        assert settings.is_development is False
        assert settings.is_production is True
