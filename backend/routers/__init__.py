"""
API 路由模块
"""
from .ocr import router as ocr_router
from .ai import router as ai_router
from .history import router as history_router
from .settings import router as settings_router

__all__ = ["ocr_router", "ai_router", "history_router", "settings_router"]
