"""
FastAPI application entry point for the Law Firm Chatbot.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
# from fastapi.staticfiles import StaticFiles  # Not needed for Next.js frontend
# from fastapi.templating import Jinja2Templates  # Not needed for Next.js frontend

from app.api.v1 import api_router
from app.core.config import settings
from app.core.exceptions import ChatbotException
from app.core.logging import get_logger
from app.core.middleware import (
    APIKeyMiddleware,
    RateLimitMiddleware,
    RequestLoggingMiddleware,
    setup_cors_middleware
)
from app.services.azure_openai import get_openai_service
from app.services.azure_search import get_search_service

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager for startup and shutdown events.
    """
    # Startup
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    logger.info(f"Environment: {settings.environment}")
    
    try:
        # Initialize Azure services
        logger.info("Initializing Azure services...")
        
        # Ensure search index exists
        embedding_dimensions = await get_openai_service().get_embedding_dimensions()
        await get_search_service().ensure_index_exists(embedding_dimensions)
        
        logger.info("Azure services initialized successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize services: {str(e)}")
        # Don't prevent startup - let health checks handle service availability
    
    yield
    
    # Shutdown
    logger.info(f"Shutting down {settings.app_name}")


def create_application() -> FastAPI:
    """
    Create and configure the FastAPI application.
    
    Returns:
        Configured FastAPI application
    """
    # Create FastAPI app
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Law Firm Chatbot - Document Processing and Search API",
        docs_url="/docs" if settings.is_development else None,
        redoc_url="/redoc" if settings.is_development else None,
        lifespan=lifespan
    )
    
    # Set up CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"] if settings.is_development else ["https://yourdomain.com"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID", "X-Process-Time"]
    )
    
    # Add custom middleware
    app.add_middleware(RequestLoggingMiddleware)
    app.add_middleware(APIKeyMiddleware, api_key=settings.api_key)
    app.add_middleware(
        RateLimitMiddleware, 
        requests_per_minute=settings.rate_limit_requests
    )
    
    # Include API routes
    app.include_router(api_router, prefix="/api/v1")
    
    # Note: Static files are now served by Next.js frontend
    # app.mount("/static", StaticFiles(directory="frontend/static"), name="static")
    
    # Set up templates (keeping for API documentation)
    # templates = Jinja2Templates(directory="frontend/templates")
    
    # Global exception handlers
    @app.exception_handler(ChatbotException)
    async def chatbot_exception_handler(request: Request, exc: ChatbotException):
        """Handle custom chatbot exceptions."""
        logger.error(f"Chatbot error: {exc.message} - Details: {exc.details}")
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": exc.message,
                "details": exc.details,
                "request_id": getattr(request.state, "request_id", None)
            }
        )
    
    @app.exception_handler(ValueError)
    async def value_error_handler(request: Request, exc: ValueError):
        """Handle value errors."""
        logger.error(f"Value error: {str(exc)}")
        return JSONResponse(
            status_code=400,
            content={
                "error": "Invalid input",
                "details": {"message": str(exc)},
                "request_id": getattr(request.state, "request_id", None)
            }
        )
    
    @app.exception_handler(500)
    async def internal_server_error_handler(request: Request, exc: Exception):
        """Handle internal server errors."""
        logger.error(f"Internal server error: {str(exc)}")
        return JSONResponse(
            status_code=500,
            content={
                "error": "Internal server error",
                "details": {"message": "An unexpected error occurred"},
                "request_id": getattr(request.state, "request_id", None)
            }
        )
    
    # Root endpoint
    @app.get("/")
    async def root():
        """Root endpoint - API is running, frontend is on port 3000."""
        return {
            "message": "Law Firm Chatbot API is running",
            "frontend_url": "http://localhost:3000",
            "api_docs": "/docs"
        }
    
    # Note: Frontend routes are now handled by Next.js on port 3000
    # @app.get("/admin")
    # async def admin_dashboard(request: Request):
    #     """Serve the admin dashboard."""
    #     return templates.TemplateResponse("admin.html", {"request": request})
    # 
    # @app.get("/chat")
    # async def user_chat(request: Request):
    #     """Serve the user chat interface."""
    #     return templates.TemplateResponse("chat.html", {"request": request})
    
    logger.info(f"FastAPI application created - {settings.app_name} v{settings.app_version}")
    return app


# Create the application instance
app = create_application()


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.is_development,
        log_level=settings.log_level.lower()
    )
