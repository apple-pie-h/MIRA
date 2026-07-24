"""
Central API Router uniting all sub-routers.
"""

from fastapi import APIRouter
from app.api.routes import upload, chat, voice, legal, advisor, ask, advisor_marketplace

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(upload.router)
api_router.include_router(chat.router)
api_router.include_router(voice.router)
api_router.include_router(legal.router)
api_router.include_router(advisor.router)
api_router.include_router(advisor_marketplace.router)
api_router.include_router(ask.router)
