"""
Health check and system status endpoints.
"""

from datetime import datetime

from fastapi import APIRouter, HTTPException

from app.core.config import settings
from app.core.logging import get_logger
from app.services.azure_blob import get_blob_service
from app.services.azure_openai import get_openai_service
from app.services.azure_search import get_search_service

logger = get_logger(__name__)
router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check():
    """
    Basic health check endpoint.
    
    Returns:
        System health status
    """
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": settings.app_version,
        "environment": settings.environment
    }


@router.get("/health/detailed")
async def detailed_health_check():
    """
    Detailed health check including Azure services.
    
    Returns:
        Detailed system health status
    """
    try:
        health_status = {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "version": settings.app_version,
            "environment": settings.environment,
            "services": {}
        }
        
        # Check Azure Blob Storage
        try:
            # Try to list containers (lightweight operation)
            await get_blob_service()._ensure_container_exists()
            health_status["services"]["blob_storage"] = {
                "status": "healthy",
                "container": settings.azure_blob_container_name
            }
        except Exception as e:
            health_status["services"]["blob_storage"] = {
                "status": "unhealthy",
                "error": str(e)
            }
        
        # Check Azure OpenAI
        try:
            # Get embedding dimensions (lightweight operation)
            dimensions = await get_openai_service().get_embedding_dimensions()
            health_status["services"]["azure_openai"] = {
                "status": "healthy",
                "model": settings.azure_openai_embedding_model,
                "embedding_dimensions": dimensions
            }
        except Exception as e:
            health_status["services"]["azure_openai"] = {
                "status": "unhealthy",
                "error": str(e)
            }
        
        # Check Azure Cognitive Search
        try:
            # Get index statistics
            stats = await get_search_service().get_index_statistics()
            health_status["services"]["cognitive_search"] = {
                "status": "healthy",
                "index_name": settings.azure_search_index_name,
                "total_documents": stats.get("total_chunks", 0)
            }
        except Exception as e:
            health_status["services"]["cognitive_search"] = {
                "status": "unhealthy",
                "error": str(e)
            }
        
        # Determine overall status
        service_statuses = [
            service["status"] for service in health_status["services"].values()
        ]
        
        if all(status == "healthy" for status in service_statuses):
            health_status["status"] = "healthy"
        elif any(status == "healthy" for status in service_statuses):
            health_status["status"] = "degraded"
        else:
            health_status["status"] = "unhealthy"
        
        return health_status
        
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=500, detail="Health check failed")


@router.get("/health/ready")
async def readiness_check():
    """
    Kubernetes-style readiness check.
    
    Returns:
        Readiness status
    """
    try:
        # Check if essential services are available
        await get_blob_service()._ensure_container_exists()
        await get_openai_service().get_embedding_dimensions()
        
        return {"status": "ready"}
        
    except Exception as e:
        logger.error(f"Readiness check failed: {str(e)}")
        raise HTTPException(status_code=503, detail="Service not ready")


@router.get("/health/live")
async def liveness_check():
    """
    Kubernetes-style liveness check.
    
    Returns:
        Liveness status
    """
    return {"status": "alive"}
