"""
工具函数
"""
import uuid
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Optional


def generate_id() -> str:
    """生成唯一ID"""
    return str(uuid.uuid4())


def generate_short_id() -> str:
    """生成短ID（用于会话等）"""
    return hashlib.md5(str(uuid.uuid4()).encode()).hexdigest()[:12]


def get_file_extension(filename: str) -> str:
    """获取文件扩展名（小写）"""
    return Path(filename).suffix.lower().lstrip(".")


def get_file_type(filename: str) -> str:
    """根据文件扩展名获取文件类型"""
    ext = get_file_extension(filename)
    type_mapping = {
        "pdf": "pdf",
        "doc": "word",
        "docx": "word",
        "txt": "txt",
        "md": "markdown",
        "markdown": "markdown",
    }
    return type_mapping.get(ext, "unknown")


def format_file_size(size_bytes: int) -> str:
    """格式化文件大小"""
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def format_datetime(dt: datetime) -> str:
    """格式化日期时间"""
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def truncate_text(text: str, max_length: int = 200) -> str:
    """截断文本"""
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."


def ensure_dir(path: str) -> Path:
    """确保目录存在"""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p
