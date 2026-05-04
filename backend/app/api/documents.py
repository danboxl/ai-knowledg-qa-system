"""
文档管理API路由
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from typing import List
import os
import shutil

from ..schemas import (
    DocumentResponse,
    DocumentListResponse,
    DocumentDeleteResponse,
    DocumentContentResponse,
    DocumentChunk
)
from ..services import document_store, vector_store, embedding_service, document_processor
from ..utils import get_file_type, generate_id
from ..core.config import settings
from ..models import DocumentStatus

router = APIRouter(prefix="/documents", tags=["文档管理"])


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    """上传并处理文档"""
    # 检查文件大小
    file.file.seek(0, 2)
    file_size = file.file.tell()
    file.file.seek(0)

    if file_size > settings.max_upload_size:
        raise HTTPException(
            status_code=400,
            detail=f"文件大小超过限制 ({settings.max_upload_size / 1024 / 1024:.0f}MB)"
        )

    # 检查文件类型
    file_type = get_file_type(file.filename)
    if file_type == "unknown":
        raise HTTPException(
            status_code=400,
            detail="不支持的文件类型，请上传 PDF、Word、TXT 或 Markdown 文件"
        )

    # 保存文件
    upload_dir = settings.get_upload_dir()
    file_id = generate_id()
    file_path = upload_dir / f"{file_id}_{file.filename}"

    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"文件保存失败: {str(e)}")

    # 创建文档记录
    doc = document_store.create_document(
        filename=file.filename,
        file_path=str(file_path),
        file_type=file_type,
        file_size=file_size
    )

    # 后台处理文档
    background_tasks.add_task(
        process_document_task,
        doc_id=doc.id,
        file_path=str(file_path),
        filename=file.filename
    )

    return DocumentResponse(
        id=doc.id,
        filename=doc.filename,
        file_type=doc.file_type,
        file_size=doc.file_size,
        status=doc.status,
        chunk_count=doc.chunk_count,
        created_at=doc.created_at,
        updated_at=doc.updated_at
    )


def process_document_task(doc_id: str, file_path: str, filename: str):
    """后台处理文档任务"""
    import asyncio
    import concurrent.futures

    def _process_sync():
        """同步包装器，用于在线程池中执行"""
        loop = None
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(_process_async())
        except Exception as e:
            print(f"文档处理失败: {doc_id}, 错误: {e}")
        finally:
            if loop:
                loop.close()

    async def _process_async():
        """异步处理逻辑"""
        try:
            # 1. 提取文档内容
            result = document_processor.process_file(file_path, filename)

            if not result["success"]:
                document_store.update_document(
                    doc_id,
                    status=DocumentStatus.FAILED.value,
                    error_message=result["error"]
                )
                return

            content = result["content"]

            if not content or len(content.strip()) < 10:
                document_store.update_document(
                    doc_id,
                    status=DocumentStatus.FAILED.value,
                    error_message="文档内容提取失败或内容过少"
                )
                return

            # 2. 分割文本
            chunks = document_processor.split_text(content)

            if not chunks:
                document_store.update_document(
                    doc_id,
                    status=DocumentStatus.FAILED.value,
                    error_message="文档分割失败"
                )
                return

            # 3. 向量化并存储
            texts = [chunk["content"] for chunk in chunks]
            embeddings = embedding_service.embed_texts(texts)

            ids = [chunk["chunk_id"] for chunk in chunks]
            metadatas = [
                {
                    "document_id": doc_id,
                    "filename": filename,
                    "chunk_index": chunk["index"]
                }
                for chunk in chunks
            ]

            vector_store.add_documents(
                collection_name="documents",
                ids=ids,
                embeddings=embeddings,
                documents=texts,
                metadatas=metadatas
            )

            # 4. 更新文档状态
            document_store.update_document(
                doc_id,
                status=DocumentStatus.READY.value,
                chunk_count=len(chunks)
            )

            print(f"文档处理完成: {filename}, 块数: {len(chunks)}")

        except Exception as e:
            document_store.update_document(
                doc_id,
                status=DocumentStatus.FAILED.value,
                error_message=str(e)
            )
            print(f"文档处理失败: {doc_id}, 错误: {e}")

    # 使用线程池执行同步包装器，避免事件循环冲突
    executor = concurrent.futures.ThreadPoolExecutor(max_workers=1)
    executor.submit(_process_sync)
    executor.shutdown(wait=False)


@router.get("/list", response_model=DocumentListResponse)
async def list_documents():
    """获取文档列表"""
    documents = document_store.list_documents()
    documents.sort(key=lambda d: d.created_at, reverse=True)

    return DocumentListResponse(
        total=len(documents),
        documents=[
            DocumentResponse(
                id=doc.id,
                filename=doc.filename,
                file_type=doc.file_type,
                file_size=doc.file_size,
                status=doc.status,
                chunk_count=doc.chunk_count,
                created_at=doc.created_at,
                updated_at=doc.updated_at
            )
            for doc in documents
        ]
    )


@router.get("/{doc_id}", response_model=DocumentResponse)
async def get_document(doc_id: str):
    """获取单个文档信息"""
    doc = document_store.get_document(doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")

    return DocumentResponse(
        id=doc.id,
        filename=doc.filename,
        file_type=doc.file_type,
        file_size=doc.file_size,
        status=doc.status,
        chunk_count=doc.chunk_count,
        created_at=doc.created_at,
        updated_at=doc.updated_at
    )


@router.get("/{doc_id}/content", response_model=DocumentContentResponse)
async def get_document_content(doc_id: str):
    """获取文档内容片段"""
    doc = document_store.get_document(doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")

    if doc.status != "ready":
        raise HTTPException(status_code=400, detail="文档尚未处理完成，无法预览内容")

    # 从向量库中获取该文档的所有块
    chunks = vector_store.get_chunks_by_document_id("documents", doc_id)

    return DocumentContentResponse(
        document_id=doc_id,
        filename=doc.filename,
        chunks=[
            DocumentChunk(chunk_index=chunk["chunk_index"], content=chunk["content"])
            for chunk in chunks
        ]
    )


@router.delete("/{doc_id}", response_model=DocumentDeleteResponse)
async def delete_document(doc_id: str):
    """删除文档"""
    doc = document_store.get_document(doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")

    # 从向量库中删除相关块
    vector_store.delete_by_document_id("documents", doc_id)

    # 删除文档记录和文件
    success = document_store.delete_document(doc_id)

    if success:
        return DocumentDeleteResponse(
            success=True,
            message=f"文档 '{doc.filename}' 已删除"
        )
    else:
        raise HTTPException(status_code=500, detail="删除失败")


@router.get("/stats/count")
async def get_document_stats():
    """获取文档统计信息"""
    return {
        "total_documents": document_store.get_total_count(),
        "total_chunks": document_store.get_total_chunks(),
        "vector_count": vector_store.get_collection_count("documents")
    }
