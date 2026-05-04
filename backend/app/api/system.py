"""
系统API路由
"""
from fastapi import APIRouter

from ..schemas import HealthResponse, SystemStatsResponse
from ..services import vector_store, document_store, session_store, rag_service

router = APIRouter(tags=["系统"])


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """健康检查"""
    deepseek_ok = await rag_service.check_connection()
    chromadb_ok = vector_store.is_connected()

    return HealthResponse(
        status="healthy" if (deepseek_ok and chromadb_ok) else "degraded",
        version="1.0.0",
        deepseek_connected=deepseek_ok,
        chromadb_connected=chromadb_ok
    )


@router.get("/stats", response_model=SystemStatsResponse)
async def get_stats():
    """获取系统统计"""
    return SystemStatsResponse(
        total_documents=document_store.get_total_count(),
        total_chunks=document_store.get_total_chunks(),
        total_sessions=session_store.get_session_count()
    )
