"""
应用配置管理
"""
from pydantic_settings import BaseSettings
from pathlib import Path
from typing import Optional, List
import os


class Settings(BaseSettings):
    """应用配置"""

    # DeepSeek API 配置
    deepseek_api_key: str = "sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-chat"

    # 向量嵌入模型配置
    embedding_model: str = "BAAI/bge-large-zh-v1.5"
    embedding_device: str = "cpu"

    # ChromaDB 配置
    chroma_persist_directory: str = "./chroma_db"

    # 上传文件配置
    upload_dir: str = "./uploads"
    max_upload_size: int = 52428800  # 50MB

    # RAG 配置
    chunk_size: int = 500
    chunk_overlap: int = 50
    top_k: int = 5

    # 数据持久化配置
    data_dir: str = "./data"

    # CORS 配置
    cors_origins: str = "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173,http://127.0.0.1:3000"

    # API 超时配置（秒）
    api_timeout: float = 120.0

    # 服务器配置
    host: str = "0.0.0.0"
    port: int = 8000

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    def get_upload_dir(self) -> Path:
        """获取上传目录路径"""
        path = Path(self.upload_dir)
        path.mkdir(parents=True, exist_ok=True)
        return path

    def get_chroma_dir(self) -> Path:
        """获取ChromaDB持久化目录"""
        path = Path(self.chroma_persist_directory)
        path.mkdir(parents=True, exist_ok=True)
        return path

    def get_data_dir(self) -> Path:
        """获取数据持久化目录"""
        path = Path(self.data_dir)
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def cors_origins_list(self) -> List[str]:
        """获取CORS允许的源列表"""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


# 全局配置实例
settings = Settings()
