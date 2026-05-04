"""
向量数据库服务 - ChromaDB封装
"""
import chromadb
from typing import List, Dict, Any, Optional

from ..core.config import settings


class VectorStore:
    """向量数据库服务类"""

    _instance = None
    _client = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._init_client()

    def _init_client(self):
        """初始化ChromaDB客户端"""
        self._client = chromadb.PersistentClient(
            path=str(settings.get_chroma_dir())
        )

    def get_or_create_collection(self, name: str = "documents"):
        """获取或创建集合"""
        return self._client.get_or_create_collection(
            name=name,
            metadata={"description": "Knowledge base document chunks"}
        )

    def add_documents(
        self,
        collection_name: str,
        ids: List[str],
        embeddings: List[List[float]],
        documents: List[str],
        metadatas: List[Dict[str, Any]]
    ):
        """添加文档到向量库"""
        collection = self.get_or_create_collection(collection_name)
        collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas
        )

    def similarity_search(
        self,
        query_embedding: List[float],
        collection_name: str = "documents",
        top_k: int = 5,
        where: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """相似度搜索"""
        collection = self.get_or_create_collection(collection_name)

        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where,
            include=["documents", "metadatas", "distances"]
        )

        if not results["ids"] or not results["ids"][0]:
            return []

        search_results = []
        for i, doc_id in enumerate(results["ids"][0]):
            search_results.append({
                "id": doc_id,
                "content": results["documents"][0][i],
                "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                "distance": results["distances"][0][i] if results["distances"] else 0,
                "score": 1 - results["distances"][0][i] if results["distances"] else 1,
            })

        return search_results

    def delete_by_document_id(self, collection_name: str, document_id: str):
        """根据文档ID删除所有相关块"""
        collection = self.get_or_create_collection(collection_name)
        try:
            collection.delete(where={"document_id": document_id})
            print(f"成功从向量库删除文档 {document_id} 的所有块")
        except Exception as e:
            print(f"从向量库删除文档块失败: document_id={document_id}, 错误: {e}")
            raise

    def get_chunks_by_document_id(
        self,
        collection_name: str,
        document_id: str
    ) -> List[Dict[str, Any]]:
        """根据文档ID获取所有内容块"""
        collection = self.get_or_create_collection(collection_name)
        try:
            results = collection.get(
                where={"document_id": document_id},
                include=["documents", "metadatas"]
            )

            if not results["ids"]:
                return []

            chunks = []
            for i, doc_id in enumerate(results["ids"]):
                chunks.append({
                    "id": doc_id,
                    "content": results["documents"][i] if results["documents"] else "",
                    "metadata": results["metadatas"][i] if results["metadatas"] else {},
                    "chunk_index": results["metadatas"][i].get("chunk_index", i) if results["metadatas"] else i
                })

            # 按 chunk_index 排序
            chunks.sort(key=lambda x: x["chunk_index"])
            return chunks
        except Exception as e:
            print(f"获取文档块失败: document_id={document_id}, 错误: {e}")
            return []

    def get_collection_count(self, collection_name: str = "documents") -> int:
        """获取集合中的文档数量"""
        collection = self.get_or_create_collection(collection_name)
        return collection.count()

    def reset(self, collection_name: str = "documents"):
        """重置集合"""
        try:
            self._client.delete_collection(collection_name)
            print(f"成功重置向量库集合: {collection_name}")
        except Exception as e:
            print(f"重置向量库集合失败: {collection_name}, 错误: {e}")
            raise

    def is_connected(self) -> bool:
        """检查连接状态"""
        try:
            self.get_or_create_collection("test")
            return True
        except Exception:
            return False


# 全局实例
vector_store = VectorStore()
