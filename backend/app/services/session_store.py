"""
会话存储服务 - 管理聊天会话（持久化版）
"""
from typing import Dict, List, Optional
from datetime import datetime
import json

from ..utils import generate_short_id
from ..models import ChatSession, ChatMessage
from .storage import JSONFileStorage


class SessionStore:
    """会话存储服务类 - 持久化存储"""

    def __init__(self):
        self._storage = JSONFileStorage("sessions.json")
        self._sessions: Dict[str, ChatSession] = {}
        self._load_sessions()

    def _load_sessions(self):
        """从持久化存储加载会话"""
        data = self._storage.get_all()
        for session_id, session_data in data.items():
            try:
                session = self._deserialize_session(session_data)
                self._sessions[session_id] = session
            except Exception as e:
                print(f"加载会话失败 {session_id}: {e}")

    def _save_session(self, session: ChatSession):
        """保存单个会话到持久化存储"""
        self._storage.set(session.id, self._serialize_session(session))

    def _serialize_session(self, session: ChatSession) -> dict:
        """序列化会话对象"""
        return {
            "id": session.id,
            "title": session.title,
            "messages": [
                {
                    "id": msg.id,
                    "session_id": msg.session_id,
                    "role": msg.role,
                    "content": msg.content,
                    "sources": msg.sources,
                    "created_at": msg.created_at.isoformat() if isinstance(msg.created_at, datetime) else msg.created_at
                }
                for msg in session.messages
            ],
            "created_at": session.created_at.isoformat() if isinstance(session.created_at, datetime) else session.created_at,
            "updated_at": session.updated_at.isoformat() if isinstance(session.updated_at, datetime) else session.updated_at
        }

    def _deserialize_session(self, data: dict) -> ChatSession:
        """反序列化会话对象"""
        messages = []
        for msg_data in data.get("messages", []):
            created_at = msg_data["created_at"]
            if isinstance(created_at, str):
                created_at = datetime.fromisoformat(created_at)
            messages.append(ChatMessage(
                id=msg_data["id"],
                session_id=msg_data["session_id"],
                role=msg_data["role"],
                content=msg_data["content"],
                sources=msg_data.get("sources", []),
                created_at=created_at
            ))

        created_at = data["created_at"]
        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)

        updated_at = data["updated_at"]
        if isinstance(updated_at, str):
            updated_at = datetime.fromisoformat(updated_at)

        session = ChatSession(
            id=data["id"],
            title=data["title"],
            messages=messages,
            created_at=created_at,
            updated_at=updated_at
        )
        return session

    def create_session(self, title: Optional[str] = None) -> ChatSession:
        """创建新会话"""
        session = ChatSession(
            id=generate_short_id(),
            title=title or f"新会话 {len(self._sessions) + 1}",
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        self._sessions[session.id] = session
        self._save_session(session)
        return session

    def get_session(self, session_id: str) -> Optional[ChatSession]:
        """获取会话"""
        return self._sessions.get(session_id)

    def get_or_create_session(self, session_id: Optional[str] = None) -> ChatSession:
        """获取或创建会话"""
        if session_id and session_id in self._sessions:
            return self._sessions[session_id]
        return self.create_session()

    def update_session_title(self, session_id: str, title: str) -> Optional[ChatSession]:
        """更新会话标题"""
        session = self._sessions.get(session_id)
        if session:
            session.title = title
            session.updated_at = datetime.now()
            self._save_session(session)
        return session

    def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
        sources: List[dict] = None
    ) -> Optional[ChatMessage]:
        """添加消息到会话"""
        session = self._sessions.get(session_id)
        if session:
            message = session.add_message(role, content, sources or [])
            self._save_session(session)
            return message
        return None

    def delete_session(self, session_id: str) -> bool:
        """删除会话"""
        if session_id in self._sessions:
            del self._sessions[session_id]
            self._storage.delete(session_id)
            return True
        return False

    def list_sessions(self) -> List[ChatSession]:
        """列出所有会话，按更新时间倒序"""
        sessions = list(self._sessions.values())
        sessions.sort(key=lambda s: s.updated_at, reverse=True)
        return sessions

    def get_session_count(self) -> int:
        """获取会话总数"""
        return len(self._sessions)

    def get_session_messages(self, session_id: str) -> List[ChatMessage]:
        """获取会话的所有消息"""
        session = self._sessions.get(session_id)
        if session:
            return session.messages
        return []


# 全局实例
session_store = SessionStore()
