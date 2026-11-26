"""Modular API routers package."""

from fastapi import APIRouter

from app.routes import analytics, chat, ecopoints, health, waste

api_router = APIRouter(prefix="/api")
api_router.include_router(health.router)
api_router.include_router(waste.router)
api_router.include_router(ecopoints.router)
api_router.include_router(analytics.router)
api_router.include_router(chat.router)

__all__ = ["api_router"]
