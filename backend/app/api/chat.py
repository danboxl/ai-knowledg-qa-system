"""
聊天API路由
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
import json

from ..schemas import ChatRequest, ChatResponse
from ..services import rag_service, session_store

router = APIRouter(prefix="/chat", tags=["问答"])


@router.post("/ask", response_model=ChatResponse)
async def ask_question(request: ChatRequest):
    """非流式问答"""
    # 获取或创建会话
    session = session_store.get_or_create_session(request.session_id)

    # 生成答案
    result = await rag_service.generate_answer(
        query=request.query,
        session_id=session.id,
        top_k=request.top_k
    )

    return ChatResponse(
        answer=result["answer"],
        sources=result.get("sources", []),
        session_id=result.get("session_id", session.id),
        references=result.get("sources", [])
    )


@router.post("/ask/stream")
async def ask_question_stream(request: ChatRequest):
    """流式问答"""
    # 获取或创建会话
    session = session_store.get_or_create_session(request.session_id)

    async def generate():
        try:
            async for chunk in rag_service.generate_answer_stream(
                query=request.query,
                session_id=session.id,
                top_k=request.top_k
            ):
                yield f"data: {chunk}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'content': str(e)}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'type': 'close'}, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )
