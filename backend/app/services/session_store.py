"""
会话存储服务 - 管理聊天会话
"""
from typing import Dict, List, Optional
from datetime import datetime

from ..utils import generate_short_id
from ..models import ChatSession, ChatMessage


class SessionStore:
    """会话存储服务类 - 内存存储"""

    def __init__(self):
        self._sessions: Dict[str, ChatSession] = {}

    def create_session(self, title: Optional[str] = None) -> ChatSession:
        """创建新会话"""
        session = ChatSession(
            id=generate_short_id(),
            title=title or f"新会话 {len(self._sessions) + 1}",
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        self._sessions[session.id] = session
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
            return message
        return None

    def delete_session(self, session_id: str) -> bool:
        """删除会话"""
        if session_id in self._sessions:
            del self._sessions[session_id]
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
