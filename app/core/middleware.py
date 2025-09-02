"""
Custom middleware for the law firm chatbot application.
"""

import time
import uuid
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.cors import CORSMiddleware

from app.core.exceptions import AuthenticationError, RateLimitError
from app.core.logging import get_logger

logger = get_logger(__name__)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware to log HTTP requests and responses."""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Process request and log details."""
        # Generate request ID
        request_id = str(uuid.uuid4())[:8]
        request.state.request_id = request_id
        
        # Log request start
        start_time = time.time()
        client_ip = request.client.host if request.client else "unknown"
        
        logger.info(
            f"Request {request_id} started: {request.method} {request.url.path} "
            f"from {client_ip}"
        )
        
        try:
            # Process request
            response = await call_next(request)
            
            # Log request completion
            process_time = time.time() - start_time
            logger.info(
                f"Request {request_id} completed: {response.status_code} "
                f"in {process_time:.3f}s"
            )
            
            # Add request ID to response headers
            response.headers["X-Request-ID"] = request_id
            response.headers["X-Process-Time"] = f"{process_time:.3f}"
            
            return response
            
        except Exception as e:
            # Log request error
            process_time = time.time() - start_time
            logger.error(
                f"Request {request_id} failed: {str(e)} "
                f"in {process_time:.3f}s"
            )
            raise


class APIKeyMiddleware(BaseHTTPMiddleware):
    """Middleware to validate API key authentication."""
    
    # Paths that don't require authentication
    EXEMPT_PATHS = ["/docs", "/redoc", "/openapi.json", "/api/v1/health", "/", "/favicon.ico"]
    
    def __init__(self, app, api_key: str):
        super().__init__(app)
        self.api_key = api_key
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Validate API key for protected endpoints."""
        # Skip authentication for exempt paths
        if any(request.url.path.startswith(path) for path in self.EXEMPT_PATHS):
            return await call_next(request)
        
        # Check for API key in headers
        api_key = request.headers.get("X-API-Key")
        if not api_key:
            # Also check Authorization header with Bearer token
            auth_header = request.headers.get("Authorization", "")
            if auth_header.startswith("Bearer "):
                api_key = auth_header[7:]  # Remove "Bearer " prefix
        
        if not api_key or api_key != self.api_key:
            logger.warning(f"Unauthorized access attempt from {request.client.host if request.client else 'unknown'}")
            raise AuthenticationError("Invalid or missing API key")
        
        # Set authenticated flag for downstream handlers
        request.state.authenticated = True
        
        return await call_next(request)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Simple in-memory rate limiting middleware."""
    
    def __init__(self, app, requests_per_minute: int = 60):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.request_counts = {}  # client_ip -> (timestamp, count)
        self.window_size = 60  # 1 minute window
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Apply rate limiting based on client IP."""
        client_ip = request.client.host if request.client else "unknown"
        current_time = time.time()
        
        # Clean old entries
        self._cleanup_old_entries(current_time)
        
        # Check rate limit
        if client_ip in self.request_counts:
            window_start, count = self.request_counts[client_ip]
            if current_time - window_start < self.window_size:
                if count >= self.requests_per_minute:
                    logger.warning(f"Rate limit exceeded for {client_ip}")
                    raise RateLimitError(
                        f"Rate limit exceeded. Maximum {self.requests_per_minute} requests per minute."
                    )
                # Increment count
                self.request_counts[client_ip] = (window_start, count + 1)
            else:
                # New window
                self.request_counts[client_ip] = (current_time, 1)
        else:
            # First request from this IP
            self.request_counts[client_ip] = (current_time, 1)
        
        return await call_next(request)
    
    def _cleanup_old_entries(self, current_time: float):
        """Remove old entries from rate limit tracking."""
        expired_ips = [
            ip for ip, (timestamp, _) in self.request_counts.items()
            if current_time - timestamp > self.window_size
        ]
        for ip in expired_ips:
            del self.request_counts[ip]


def setup_cors_middleware(app):
    """Set up CORS middleware with appropriate settings."""
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID", "X-Process-Time"]
    )


def verify_api_key(api_key: str) -> bool:
    """
    Verify the provided API key.
    
    Args:
        api_key: The API key to verify
        
    Returns:
        bool: True if the API key is valid, False otherwise
    """
    from app.core.config import settings
    return api_key == settings.api_key if settings.api_key else True
