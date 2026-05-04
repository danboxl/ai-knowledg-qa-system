"""
持久化存储服务 - 基于 JSON 文件的持久化存储
"""
import json
import os
import threading
from pathlib import Path
from typing import Dict, Any, Optional, List, TypeVar, Generic
from datetime import datetime
from filelock import FileLock

from ..core.config import settings

T = TypeVar('T')


class JSONFileStorage(Generic[T]):
    """JSON 文件存储基类，提供线程安全的持久化存储"""

    def __init__(self, storage_file: str):
        self._storage_file = settings.get_data_dir() / storage_file
        self._lock_file = str(self._storage_file) + ".lock"
        self._lock = threading.Lock()
        self._data: Dict[str, Any] = {}
        self._initialized = False

    def _ensure_dir(self):
        """确保存储目录存在"""
        self._storage_file.parent.mkdir(parents=True, exist_ok=True)

    def _load(self):
        """从文件加载数据"""
        if self._initialized:
            return

        self._ensure_dir()

        if self._storage_file.exists():
            try:
                with open(self._storage_file, 'r', encoding='utf-8') as f:
                    self._data = json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                print(f"加载存储文件失败: {e}，将使用空数据")
                self._data = {}
        else:
            self._data = {}

        self._initialized = True

    def _save(self):
        """保存数据到文件"""
        self._ensure_dir()

        lock = FileLock(self._lock_file, timeout=10)
        try:
            with lock:
                with open(self._storage_file, 'w', encoding='utf-8') as f:
                    json.dump(self._data, f, ensure_ascii=False, indent=2, default=self._json_serializer)
        except Exception as e:
            print(f"保存存储文件失败: {e}")
            raise

    def _json_serializer(self, obj):
        """JSON 序列化器，处理特殊类型"""
        if isinstance(obj, datetime):
            return obj.isoformat()
        if isinstance(obj, set):
            return list(obj)
        raise TypeError(f"无法序列化类型 {type(obj)}")

    def get_all(self) -> Dict[str, Any]:
        """获取所有数据"""
        self._load()
        return self._data.copy()

    def get(self, key: str) -> Optional[Any]:
        """获取数据"""
        self._load()
        return self._data.get(key)

    def set(self, key: str, value: Any):
        """设置数据"""
        self._load()
        self._data[key] = value
        self._save()

    def delete(self, key: str) -> bool:
        """删除数据"""
        self._load()
        if key in self._data:
            del self._data[key]
            self._save()
            return True
        return False

    def keys(self) -> List[str]:
        """获取所有键"""
        self._load()
        return list(self._data.keys())

    def values(self) -> List[Any]:
        """获取所有值"""
        self._load()
        return list(self._data.values())

    def items(self):
        """获取所有键值对"""
        self._load()
        return self._data.items()

    def __len__(self) -> int:
        self._load()
        return len(self._data)

    def clear(self):
        """清空所有数据"""
        self._load()
        self._data = {}
        self._save()
