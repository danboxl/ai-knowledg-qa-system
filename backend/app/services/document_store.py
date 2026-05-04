"""
文档存储服务 - 管理文档元数据
"""
from typing import Dict, List, Optional
from datetime import datetime
from pathlib import Path
import os

from ..core.config import settings
from ..utils import generate_id
from ..models import Document, DocumentStatus


class DocumentStore:
    """文档存储服务类 - 内存存储"""

    def __init__(self):
        self._documents: Dict[str, Document] = {}

    def create_document(
        self,
        filename: str,
        file_path: str,
        file_type: str,
        file_size: int
    ) -> Document:
        """创建新文档记录"""
        doc = Document(
            id=generate_id(),
            filename=filename,
            file_type=file_type,
            file_size=file_size,
            file_path=file_path,
            status=DocumentStatus.PROCESSING.value,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        self._documents[doc.id] = doc
        return doc

    def get_document(self, doc_id: str) -> Optional[Document]:
        """获取文档"""
        return self._documents.get(doc_id)

    def update_document(
        self,
        doc_id: str,
        status: Optional[str] = None,
        chunk_count: Optional[int] = None,
        error_message: Optional[str] = None
    ) -> Optional[Document]:
        """更新文档状态"""
        doc = self._documents.get(doc_id)
        if doc:
            if status is not None:
                doc.status = status
            if chunk_count is not None:
                doc.chunk_count = chunk_count
            if error_message is not None:
                doc.error_message = error_message
            doc.updated_at = datetime.now()
        return doc

    def delete_document(self, doc_id: str) -> bool:
        """删除文档"""
        doc = self._documents.get(doc_id)
        if doc:
            # 删除物理文件
            try:
                if os.path.exists(doc.file_path):
                    os.remove(doc.file_path)
            except Exception:
                pass
            del self._documents[doc_id]
            return True
        return False

    def list_documents(self) -> List[Document]:
        """列出所有文档"""
        return list(self._documents.values())

    def get_total_count(self) -> int:
        """获取文档总数"""
        return len(self._documents)

    def get_total_chunks(self) -> int:
        """获取所有文档的块总数"""
        return sum(doc.chunk_count for doc in self._documents.values())


# 全局实例
document_store = DocumentStore()
