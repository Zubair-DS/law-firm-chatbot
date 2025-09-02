"""
Custom exceptions for the law firm chatbot application.
"""

from typing import Any, Dict, Optional


class ChatbotException(Exception):
    """Base exception class for the chatbot application."""
    
    def __init__(
        self, 
        message: str, 
        details: Optional[Dict[str, Any]] = None,
        status_code: int = 500
    ):
        self.message = message
        self.details = details or {}
        self.status_code = status_code
        super().__init__(self.message)


class ValidationError(ChatbotException):
    """Exception raised for validation errors."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, details, status_code=422)


class AuthenticationError(ChatbotException):
    """Exception raised for authentication errors."""
    
    def __init__(self, message: str = "Authentication failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, details, status_code=401)


class AuthorizationError(ChatbotException):
    """Exception raised for authorization errors."""
    
    def __init__(self, message: str = "Insufficient permissions", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, details, status_code=403)


class NotFoundError(ChatbotException):
    """Exception raised when a resource is not found."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, details, status_code=404)


class ConflictError(ChatbotException):
    """Exception raised for resource conflicts."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, details, status_code=409)


class ProcessingError(ChatbotException):
    """Exception raised for document processing errors."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, details, status_code=500)


class ExternalServiceError(ChatbotException):
    """Exception raised for external service errors."""
    
    def __init__(self, service: str, message: str, details: Optional[Dict[str, Any]] = None):
        full_message = f"{service} service error: {message}"
        super().__init__(full_message, details, status_code=502)


class RateLimitError(ChatbotException):
    """Exception raised when rate limit is exceeded."""
    
    def __init__(self, message: str = "Rate limit exceeded", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, details, status_code=429)


class FileUploadError(ChatbotException):
    """Exception raised for file upload errors."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, details, status_code=400)


class TextExtractionError(ProcessingError):
    """Exception raised for text extraction errors."""
    
    def __init__(self, file_type: str, message: str, details: Optional[Dict[str, Any]] = None):
        full_message = f"Text extraction failed for {file_type}: {message}"
        super().__init__(full_message, details)


class ChatServiceError(ChatbotException):
    """Exception raised for Azure OpenAI chat service errors."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, details, status_code=500)
