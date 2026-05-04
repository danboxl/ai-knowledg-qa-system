"""
会话管理API路由
"""
from fastapi import APIRouter, HTTPException
from typing import Optional

from ..schemas import SessionResponse, SessionListResponse, SessionDeleteResponse
from ..services import session_store

router = APIRouter(prefix="/sessions", tags=["会话管理"])


@router.get("/list", response_model=SessionListResponse)
async def list_sessions():
    """获取会话列表"""
    sessions = session_store.list_sessions()

    return SessionListResponse(
        total=len(sessions),
        sessions=[
            SessionResponse(
                id=session.id,
                title=session.title,
                message_count=session.message_count,
                created_at=session.created_at,
                updated_at=session.updated_at
            )
            for session in sessions
        ]
    )


@router.get("/{session_id}", response_model=SessionResponse)
async def get_session(session_id: str):
    """获取单个会话信息"""
    session = session_store.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")

    return SessionResponse(
        id=session.id,
        title=session.title,
        message_count=session.message_count,
        created_at=session.created_at,
        updated_at=session.updated_at
    )


@router.get("/{session_id}/messages")
async def get_session_messages(session_id: str):
    """获取会话消息列表"""
    session = session_store.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")

    return {
        "session_id": session.id,
        "title": session.title,
        "messages": [
            {
                "id": msg.id,
                "role": msg.role,
                "content": msg.content,
                "sources": msg.sources,
                "created_at": msg.created_at.isoformat()
            }
            for msg in session.messages
        ]
    }


@router.put("/{session_id}/title")
async def update_session_title(session_id: str, title: str):
    """更新会话标题"""
    session = session_store.update_session_title(session_id, title)
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")

    return {"success": True, "title": session.title}


@router.delete("/{session_id}", response_model=SessionDeleteResponse)
async def delete_session(session_id: str):
    """删除会话"""
    session = session_store.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")

    success = session_store.delete_session(session_id)

    if success:
        return SessionDeleteResponse(
            success=True,
            message=f"会话 '{session.title}' 已删除"
        )
    else:
        raise HTTPException(status_code=500, detail="删除失败")


@router.post("/create")
async def create_session(title: Optional[str] = None):
    """创建新会话"""
    session = session_store.create_session(title)

    return SessionResponse(
        id=session.id,
        title=session.title,
        message_count=0,
        created_at=session.created_at,
        updated_at=session.updated_at
    )
