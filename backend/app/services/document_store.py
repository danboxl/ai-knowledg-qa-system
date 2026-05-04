"""
文档存储服务 - 管理文档元数据（持久化版）
"""
from typing import Dict, List, Optional
from datetime import datetime
from pathlib import Path
import os

from ..core.config import settings
from ..utils import generate_id
from ..models import Document, DocumentStatus
from .storage import JSONFileStorage


class DocumentStore:
    """文档存储服务类 - 持久化存储"""

    def __init__(self):
        self._storage = JSONFileStorage("documents.json")
        self._documents: Dict[str, Document] = {}
        self._load_documents()

    def _load_documents(self):
        """从持久化存储加载文档"""
        data = self._storage.get_all()
        for doc_id, doc_data in data.items():
            try:
                doc = self._deserialize_document(doc_data)
                self._documents[doc_id] = doc
            except Exception as e:
                print(f"加载文档失败 {doc_id}: {e}")

    def _save_document(self, doc: Document):
        """保存单个文档到持久化存储"""
        self._storage.set(doc.id, self._serialize_document(doc))

    def _serialize_document(self, doc: Document) -> dict:
        """序列化文档对象"""
        return {
            "id": doc.id,
            "filename": doc.filename,
            "file_type": doc.file_type,
            "file_size": doc.file_size,
            "file_path": doc.file_path,
            "status": doc.status,
            "chunk_count": doc.chunk_count,
            "error_message": doc.error_message,
            "created_at": doc.created_at.isoformat() if isinstance(doc.created_at, datetime) else doc.created_at,
            "updated_at": doc.updated_at.isoformat() if isinstance(doc.updated_at, datetime) else doc.updated_at
        }

    def _deserialize_document(self, data: dict) -> Document:
        """反序列化文档对象"""
        created_at = data["created_at"]
        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)

        updated_at = data["updated_at"]
        if isinstance(updated_at, str):
            updated_at = datetime.fromisoformat(updated_at)

        return Document(
            id=data["id"],
            filename=data["filename"],
            file_type=data["file_type"],
            file_size=data["file_size"],
            file_path=data["file_path"],
            status=data.get("status", DocumentStatus.UPLOADING.value),
            chunk_count=data.get("chunk_count", 0),
            error_message=data.get("error_message"),
            created_at=created_at,
            updated_at=updated_at
        )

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
        self._save_document(doc)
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
            self._save_document(doc)
        return doc

    def delete_document(self, doc_id: str) -> bool:
        """删除文档"""
        doc = self._documents.get(doc_id)
        if doc:
            file_deleted = False
            file_error = None

            if os.path.exists(doc.file_path):
                try:
                    os.remove(doc.file_path)
                    file_deleted = True
                except Exception as e:
                    file_error = str(e)
                    print(f"删除文档文件失败: {doc.file_path}, 错误: {e}")

            if file_error and not file_deleted:
                print(f"警告: 文档记录已删除但文件未删除: {doc.file_path}")

            del self._documents[doc_id]
            self._storage.delete(doc_id)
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
