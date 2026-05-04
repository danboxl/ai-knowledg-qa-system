"""
Pydantic Schemas - 请求/响应数据模型
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class DocumentType(str, Enum):
    """文档类型枚举"""
    PDF = "pdf"
    WORD = "word"
    TXT = "txt"
    MARKDOWN = "markdown"
    UNKNOWN = "unknown"


class DocumentStatus(str, Enum):
    """文档状态枚举"""
    UPLOADING = "uploading"
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"


# ============ 文档相关 Schemas ============

class DocumentBase(BaseModel):
    """文档基础模型"""
    filename: str
    file_type: DocumentType
    file_size: int


class DocumentCreate(DocumentBase):
    """创建文档请求"""
    pass


class DocumentResponse(DocumentBase):
    """文档响应模型"""
    id: str
    status: DocumentStatus
    chunk_count: int = 0
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DocumentListResponse(BaseModel):
    """文档列表响应"""
    total: int
    documents: List[DocumentResponse]


class DocumentDeleteResponse(BaseModel):
    """删除文档响应"""
    success: bool
    message: str


class DocumentChunk(BaseModel):
    """文档内容片段"""
    chunk_index: int
    content: str


class DocumentContentResponse(BaseModel):
    """文档内容预览响应"""
    document_id: str
    filename: str
    chunks: List[DocumentChunk]


# ============ 聊天相关 Schemas ============

class ChatMessage(BaseModel):
    """聊天消息模型"""
    role: str = Field(..., description="角色: user/assistant/system")
    content: str = Field(..., description="消息内容")


class ChatRequest(BaseModel):
    """聊天请求"""
    query: str = Field(..., min_length=1, description="用户问题")
    session_id: Optional[str] = Field(None, description="会话ID，不传则创建新会话")
    top_k: Optional[int] = Field(None, ge=1, le=20, description="检索的文档块数量")


class ChatStreamRequest(ChatRequest):
    """流式聊天请求"""
    pass


class ChatResponse(BaseModel):
    """聊天响应（非流式）"""
    answer: str
    sources: List[Dict[str, Any]] = Field(default_factory=list, description="参考来源")
    session_id: str
    references: List[Dict[str, Any]] = Field(default_factory=list, alias="sources")

    class Config:
        populate_by_name = True


class ChatSource(BaseModel):
    """聊天来源模型"""
    document_id: str
    document_name: str
    content: str
    score: float


# ============ 会话相关 Schemas ============

class SessionResponse(BaseModel):
    """会话响应模型"""
    id: str
    title: str
    message_count: int = 0
    created_at: datetime
    updated_at: datetime


class SessionListResponse(BaseModel):
    """会话列表响应"""
    total: int
    sessions: List[SessionResponse]


class SessionDeleteResponse(BaseModel):
    """删除会话响应"""
    success: bool
    message: str


# ============ 状态相关 Schemas ============

class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str
    version: str
    deepseek_connected: bool
    chromadb_connected: bool


class SystemStatsResponse(BaseModel):
    """系统统计响应"""
    total_documents: int
    total_chunks: int
    total_sessions: int
