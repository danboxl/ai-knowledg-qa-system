"""
API模块初始化
"""
from fastapi import APIRouter

from . import documents, chat, sessions, system

# 主API路由
api_router = APIRouter(prefix="/api")

# 注册子路由
api_router.include_router(documents.router)
api_router.include_router(chat.router)
api_router.include_router(sessions.router)
api_router.include_router(system.router)

__all__ = ["api_router"]
