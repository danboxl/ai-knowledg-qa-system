"""
文档处理服务 - 文档解析和分块
"""
import os
from typing import List, Dict, Any, Optional
from pathlib import Path
from datetime import datetime

from ..core.config import settings
from ..utils import generate_id, get_file_type


class DocumentProcessor:
    """文档处理服务类"""

    def __init__(self):
        self.chunk_size = settings.chunk_size
        self.chunk_overlap = settings.chunk_overlap

    def process_file(self, file_path: str, filename: str) -> Dict[str, Any]:
        """处理上传的文件，返回文本内容和元信息"""
        file_type = get_file_type(filename)
        content = ""

        try:
            if file_type == "pdf":
                content = self._extract_pdf(file_path)
            elif file_type == "word":
                content = self._extract_word(file_path)
            elif file_type == "txt":
                content = self._extract_txt(file_path)
            elif file_type == "markdown":
                content = self._extract_markdown(file_path)
            else:
                # 尝试作为纯文本处理
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        content = f.read()
                except Exception:
                    raise ValueError(f"不支持的文件类型: {file_type}")

            return {
                "success": True,
                "content": content,
                "file_type": file_type,
                "content_length": len(content)
            }

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "file_type": file_type
            }

    def _extract_pdf(self, file_path: str) -> str:
        """提取PDF文本"""
        try:
            from pypdf import PdfReader
        except ImportError:
            from PyPDF2 import PdfReader

        reader = PdfReader(file_path)
        text_parts = []

        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)

        return "\n\n".join(text_parts)

    def _extract_word(self, file_path: str) -> str:
        """提取Word文档文本"""
        from docx import Document

        doc = Document(file_path)
        paragraphs = []

        for para in doc.paragraphs:
            if para.text.strip():
                paragraphs.append(para.text)

        # 提取表格内容
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    paragraphs.append(row_text)

        return "\n\n".join(paragraphs)

    def _extract_txt(self, file_path: str) -> str:
        """提取纯文本"""
        # 尝试多种编码
        encodings = ["utf-8", "gbk", "gb2312", "latin1"]

        for encoding in encodings:
            try:
                with open(file_path, "r", encoding=encoding) as f:
                    return f.read()
            except UnicodeDecodeError:
                continue

        # 最后尝试二进制读取并解码
        with open(file_path, "rb") as f:
            return f.read().decode("utf-8", errors="ignore")

    def _extract_markdown(self, file_path: str) -> str:
        """提取Markdown文本（基本等同于纯文本）"""
        return self._extract_txt(file_path)

    def split_text(self, text: str) -> List[Dict[str, Any]]:
        """将文本分割成块"""
        # 使用简单的字符级分割
        chunks = []
        start = 0
        chunk_id = 0

        while start < len(text):
            end = min(start + self.chunk_size, len(text))

            # 尽量在句子边界分割
            if end < len(text):
                # 向前查找最后一个句号、换行或逗号
                for sep in ["。", "！", "？", "\n", ". ", "，"]:
                    last_sep = text.rfind(sep, start, end)
                    if last_sep > start + self.chunk_size // 2:
                        end = last_sep + len(sep)
                        break

            chunk_text = text[start:end].strip()

            if chunk_text:
                chunks.append({
                    "chunk_id": generate_id(),
                    "content": chunk_text,
                    "index": chunk_id,
                    "start_pos": start,
                    "end_pos": end
                })
                chunk_id += 1

            # 移动窗口（考虑重叠）
            start = end - self.chunk_overlap if end < len(text) else end

        return chunks


# 全局实例
document_processor = DocumentProcessor()
