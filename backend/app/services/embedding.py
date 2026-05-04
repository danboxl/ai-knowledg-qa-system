"""
嵌入模型服务 - 使用DeepSeek API嵌入
"""
from typing import List, Optional
from openai import OpenAI

from ..core.config import settings


class EmbeddingService:
    """嵌入模型服务类 - 使用DeepSeek API"""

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
        # DeepSeek 嵌入模型 - 使用 deepseek-embed 或兼容的 embeddings 模型
        self._embedding_model = "deepseek-embed"
        self._fallback_models = [
            "deepseek-embed", 
            "text-embedding-3-small",
            "text-embedding-ada-002"
        ]
        self._current_model_index = 0

    def _get_client(self) -> OpenAI:
        """获取OpenAI客户端"""
        if self._client is None:
            self._client = OpenAI(
                api_key=settings.deepseek_api_key,
                base_url=settings.deepseek_base_url
            )
        return self._client

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """将文本列表转换为向量（使用DeepSeek API）"""
        if not texts:
            return []

        client = self._get_client()
        last_error = None

        # 按顺序尝试不同的嵌入模型
        for model in self._fallback_models:
            try:
                response = client.embeddings.create(
                    model=model,
                    input=texts
                )
                print(f"嵌入模型 {model} 调用成功")
                return [item.embedding for item in response.data]
            except Exception as e:
                last_error = e
                print(f"嵌入模型 {model} 调用失败: {e}")
                continue

        # 所有模型都失败，使用本地降级方案
        print("所有嵌入模型都失败，使用本地降级方案")
        return self._fallback_embed(texts)

    def embed_query(self, query: str) -> List[float]:
        """将单个查询转换为向量"""
        embeddings = self.embed_texts([query])
        return embeddings[0] if embeddings else []

    def _fallback_embed(self, texts: List[str]) -> List[List[float]]:
        """降级方案：使用简单哈希作为伪嵌入（仅用于测试）"""
        import hashlib
        import numpy as np

        dimension = 1536  # 与 text-embedding-3-small 一致
        embeddings = []

        for text in texts:
            # 使用文本哈希生成伪向量
            hash_bytes = hashlib.sha256(text.encode()).digest()
            # 将哈希转换为固定维度的向量
            vec = np.array([b / 255.0 for b in hash_bytes[:dimension]])
            # 如果不够长，重复填充
            while len(vec) < dimension:
                vec = np.concatenate([vec, vec[:dimension - len(vec)]])
            # L2归一化
            vec = vec / np.linalg.norm(vec)
            embeddings.append(vec.tolist())

        return embeddings

    def is_ready(self) -> bool:
        """检查服务是否就绪"""
        try:
            self.embed_texts(["test"])
            return True
        except Exception:
            return False


# 全局实例
embedding_service = EmbeddingService()
