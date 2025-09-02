"""API v1 endpoints initialization."""

from fastapi import APIRouter

from app.api.v1.endpoints import documents, health, search, chat, voice

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(health.router)
api_router.include_router(documents.router)
api_router.include_router(search.router)
api_router.include_router(chat.router)
api_router.include_router(voice.router)
