"""
RAG问答服务 - 检索增强生成
"""
from typing import List, Dict, Any, Optional, AsyncGenerator
import json
from openai import AsyncOpenAI

from ..core.config import settings
from ..services import vector_store, embedding_service, session_store
from ..models import DocumentStatus


class RAGService:
    """RAG问答服务类"""

    def __init__(self):
        self._client = None

    @property
    def client(self) -> AsyncOpenAI:
        """获取OpenAI客户端（DeepSeek兼容）"""
        if self._client is None:
            self._client = AsyncOpenAI(
                api_key=settings.deepseek_api_key,
                base_url=settings.deepseek_base_url,
                timeout=settings.api_timeout
            )
        return self._client

    async def check_connection(self) -> bool:
        """检查DeepSeek API连接"""
        try:
            await self.client.models.list()
            return True
        except Exception as e:
            print(f"DeepSeek API连接失败: {e}")
            return False

    async def retrieve(
        self,
        query: str,
        top_k: Optional[int] = None,
        filter_document_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """检索相关文档块"""
        if top_k is None:
            top_k = settings.top_k

        # 将查询转换为向量
        query_embedding = embedding_service.embed_query(query)

        # 构建过滤条件
        where_filter = None
        if filter_document_id:
            where_filter = {"document_id": filter_document_id}

        # 执行向量检索
        results = vector_store.similarity_search(
            query_embedding=query_embedding,
            top_k=top_k,
            where=where_filter
        )

        return results

    def _build_prompt(self, query: str, context_chunks: List[Dict[str, Any]]) -> str:
        """构建提示词"""
        context_parts = []
        for i, chunk in enumerate(context_chunks, 1):
            doc_name = chunk.get("metadata", {}).get("filename", "未知文档")
            content = chunk.get("content", "")
            context_parts.append(f"[文档{i}] {doc_name}:\n{content}")

        context = "\n\n".join(context_parts)

        prompt = f"""你是一个专业的知识库问答助手。请根据以下参考文档内容，回答用户的问题。

## 参考文档
{context}

## 用户问题
{query}

## 回答要求
1. 基于参考文档内容进行回答，不要编造信息
2. 如果参考文档中没有相关信息，请明确告知用户
3. 回答要准确、简洁、有条理
4. 如需引用文档内容，请注明来源

## 回答
"""
        return prompt

    async def generate_answer(
        self,
        query: str,
        session_id: Optional[str] = None,
        top_k: Optional[int] = None
    ) -> Dict[str, Any]:
        """生成答案（非流式）"""
        # 1. 检索相关文档
        retrieved_docs = await self.retrieve(query, top_k)

        if not retrieved_docs:
            return {
                "answer": "抱歉，知识库中暂未找到与您问题相关的内容。请尝试：\n1. 上传更多相关文档\n2. 换个方式描述您的问题",
                "sources": [],
                "session_id": session_id
            }

        # 2. 构建提示词
        prompt = self._build_prompt(query, retrieved_docs)

        # 3. 调用DeepSeek API
        try:
            response = await self.client.chat.completions.create(
                model=settings.deepseek_model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=2000
            )

            answer = response.choices[0].message.content

            # 4. 保存到会话
            if session_id:
                session_store.add_message(
                    session_id=session_id,
                    role="user",
                    content=query
                )
                session_store.add_message(
                    session_id=session_id,
                    role="assistant",
                    content=answer,
                    sources=retrieved_docs
                )

            # 5. 整理来源信息
            sources = []
            seen_docs = set()
            for doc in retrieved_docs:
                doc_id = doc.get("metadata", {}).get("document_id", "")
                if doc_id and doc_id not in seen_docs:
                    seen_docs.add(doc_id)
                    sources.append({
                        "document_id": doc_id,
                        "document_name": doc.get("metadata", {}).get("filename", "未知"),
                        "content": doc.get("content", "")[:200] + "..." if len(doc.get("content", "")) > 200 else doc.get("content", ""),
                        "score": doc.get("score", 0)
                    })

            return {
                "answer": answer,
                "sources": sources,
                "session_id": session_id
            }

        except Exception as e:
            return {
                "answer": f"生成答案时出错: {str(e)}",
                "sources": [],
                "session_id": session_id
            }

    async def generate_answer_stream(
        self,
        query: str,
        session_id: Optional[str] = None,
        top_k: Optional[int] = None
    ) -> AsyncGenerator[str, None]:
        """生成答案（流式）"""
        # 1. 检索相关文档
        retrieved_docs = await self.retrieve(query, top_k)

        if not retrieved_docs:
            yield json.dumps({
                "type": "answer",
                "content": "抱歉，知识库中暂未找到与您问题相关的内容。"
            }, ensure_ascii=False)
            yield json.dumps({"type": "done"}, ensure_ascii=False)
            return

        # 2. 构建提示词
        prompt = self._build_prompt(query, retrieved_docs)

        # 3. 流式调用DeepSeek API
        full_answer = ""
        try:
            stream = await self.client.chat.completions.create(
                model=settings.deepseek_model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=2000,
                stream=True
            )

            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    full_answer += content
                    yield json.dumps({
                        "type": "content",
                        "content": content
                    }, ensure_ascii=False)

            # 4. 保存到会话
            if session_id:
                session_store.add_message(
                    session_id=session_id,
                    role="user",
                    content=query
                )
                session_store.add_message(
                    session_id=session_id,
                    role="assistant",
                    content=full_answer,
                    sources=retrieved_docs
                )

            # 5. 发送来源信息
            sources = []
            seen_docs = set()
            for doc in retrieved_docs:
                doc_id = doc.get("metadata", {}).get("document_id", "")
                if doc_id and doc_id not in seen_docs:
                    seen_docs.add(doc_id)
                    sources.append({
                        "document_id": doc_id,
                        "document_name": doc.get("metadata", {}).get("filename", "未知"),
                        "content": doc.get("content", "")[:200] + "..." if len(doc.get("content", "")) > 200 else doc.get("content", ""),
                        "score": doc.get("score", 0)
                    })

            yield json.dumps({
                "type": "sources",
                "sources": sources,
                "session_id": session_id
            }, ensure_ascii=False)

        except Exception as e:
            yield json.dumps({
                "type": "error",
                "content": f"生成答案时出错: {str(e)}"
            }, ensure_ascii=False)

        yield json.dumps({"type": "done"}, ensure_ascii=False)


# 全局实例
rag_service = RAGService()
