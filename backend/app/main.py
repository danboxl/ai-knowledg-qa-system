"""
FastAPI 应用入口
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from .core.config import settings
from .api import api_router

# 创建FastAPI应用
app = FastAPI(
    title="知识库问答系统 API",
    description="基于 FastAPI + ChromaDB + DeepSeek 的 RAG 知识库问答系统",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 配置CORS - 生产环境应通过环境变量限制具体域名
cors_origins = settings.cors_origins_list if hasattr(settings, 'cors_origins_list') else ["http://localhost:5173", "http://localhost:3000"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件目录
upload_path = settings.get_upload_dir()
if upload_path.exists():
    app.mount("/uploads", StaticFiles(directory=str(upload_path)), name="uploads")

# 注册API路由
app.include_router(api_router)


@app.on_event("startup")
async def startup_event():
    """应用启动时执行"""
    print("=" * 50)
    print("知识库问答系统启动中...")
    print(f"上传目录: {settings.get_upload_dir()}")
    print(f"ChromaDB目录: {settings.get_chroma_dir()}")
    print("=" * 50)


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时执行"""
    print("知识库问答系统已关闭")


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "知识库问答系统 API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health"
    }
