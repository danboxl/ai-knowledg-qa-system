# 知识库问答系统

基于 FastAPI + Vue 3 + ChromaDB + DeepSeek 的 RAG（检索增强生成）知识库问答系统

## 技术栈

| 层级 | 技术 |
|------|------|
| **后端** | FastAPI, Python 3.10+, ChromaDB, OpenAI SDK (DeepSeek兼容) |
| **前端** | Vue 3, TypeScript, Vite, Element Plus, Pinia, Axios |
| **向量数据库** | ChromaDB (开发环境) |
| **嵌入模型** | BAAI/bge-large-zh-v1.5 |
| **AI模型** | DeepSeek V3 / DeepSeek R1 |

## 功能特性

### 核心功能
- 📄 **文档上传与管理** - 支持 PDF、Word、TXT、Markdown 格式
- 🔍 **语义向量检索** - 基于 BGE 嵌入模型进行相似度匹配
- 💬 **智能问答** - RAG 增强生成，结合知识库内容回答
- 🌊 **流式输出** - 支持 SSE 流式响应，实时展示生成过程
- 📝 **多会话管理** - 支持创建、切换、删除会话
- 📊 **来源追溯** - 回答附带参考文档来源
- ⚙️ **系统统计** - 展示文档数量、会话数量等系统信息

### 增强功能
- 🔎 **文档搜索过滤** - 支持按文件名搜索、按状态和类型筛选
- 👁️ **文档预览** - 点击文档可预览内容片段
- 📋 **消息复制** - 一键复制 AI 回答内容
- 🎯 **来源跳转** - 点击参考来源可直接查看对应文档
- ✨ **流畅动画** - 打字机效果、消息动画、悬停反馈

## 项目结构

```
knowledge-qa-system/
├── backend/                         # 后端服务
│   ├── app/
│   │   ├── api/                    # API路由
│   │   │   ├── documents.py        # 文档管理接口
│   │   │   ├── chat.py             # 问答接口
│   │   │   ├── sessions.py         # 会话管理接口
│   │   │   └── system.py           # 系统接口
│   │   ├── core/
│   │   │   └── config.py           # 应用配置
│   │   ├── models/                 # 数据模型
│   │   ├── schemas/                # Pydantic schemas
│   │   ├── services/               # 业务逻辑
│   │   │   ├── vector_store.py     # ChromaDB向量库
│   │   │   ├── embedding.py        # 嵌入模型服务
│   │   │   ├── document.py         # 文档处理
│   │   │   ├── rag.py              # RAG问答
│   │   │   ├── document_store.py   # 文档存储
│   │   │   └── session_store.py    # 会话存储
│   │   ├── utils/                  # 工具函数
│   │   └── main.py                 # 应用入口
│   ├── uploads/                    # 上传文件存储
│   ├── chroma_db/                  # ChromaDB数据
│   ├── requirements.txt            # Python依赖
│   ├── .env                        # 环境变量配置
│   └── start.bat                   # Windows启动脚本
├── frontend/                       # 前端应用
│   ├── src/
│   │   ├── api/                    # API调用
│   │   ├── views/
│   │   │   ├── ChatView.vue        # 聊天页面
│   │   │   └── DocumentsView.vue   # 文档管理页面
│   │   ├── stores/                 # Pinia状态管理
│   │   ├── router/                 # 路由配置
│   │   └── styles/                 # 全局样式
│   ├── index.html
│   ├── package.json
│   └── vite.config.ts
└── README.md
```

## 快速开始

### 1. 环境要求

- Python 3.10+
- Node.js 18+
- DeepSeek API Key

### 2. 后端安装与启动

```bash
# 进入后端目录
cd backend

# 创建虚拟环境（推荐）
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
# 复制配置文件
copy .env.example .env
# 编辑 .env 文件，填入你的 DeepSeek API Key
```

#### .env 配置文件说明

```env
# DeepSeek API 配置
DEEPSEEK_API_KEY=sk-your-api-key-here
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat

# ChromaDB 配置
CHROMA_PERSIST_DIRECTORY=./chroma_db

# 上传文件配置
UPLOAD_DIR=./uploads
MAX_UPLOAD_SIZE=52428800

# RAG 配置
CHUNK_SIZE=500
CHUNK_OVERLAP=50
TOP_K=5
```

#### 启动后端服务

```bash
# 使用 uvicorn 启动
uvicorn app.main:app --reload --port 8000

# 或使用项目提供的脚本（Windows）
start.bat

# 或使用 PowerShell 脚本
.\start-ps.ps1
```

后端启动后，访问: http://localhost:8000/docs 查看 API 文档

### 3. 前端安装与启动

```bash
# 新开一个终端，进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端启动后，访问: http://localhost:5173

### 4. 使用流程

1. **上传文档**: 点击"文档管理" → "上传文档"，支持 PDF、Word、TXT、Markdown
2. **等待处理**: 文档会自动解析、分块、向量化存储到 ChromaDB
3. **开始问答**: 切换到"聊天"页面，输入问题即可获得基于知识库的回答
4. **会话管理**: 支持创建新会话、切换会话、删除会话

## API 接口

### 文档管理

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/documents/upload` | 上传文档 |
| GET | `/api/documents/list` | 获取文档列表 |
| GET | `/api/documents/{id}` | 获取文档详情 |
| GET | `/api/documents/{id}/content` | 获取文档内容片段（预览） |
| GET | `/api/documents/stats/count` | 获取文档统计信息 |
| DELETE | `/api/documents/{id}` | 删除文档 |

### 问答

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/chat/ask` | 发送问题（非流式） |
| POST | `/api/chat/ask/stream` | 发送问题（流式，SSE） |

### 会话管理

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/sessions/list` | 获取会话列表 |
| POST | `/api/sessions/create` | 创建新会话 |
| GET | `/api/sessions/{id}` | 获取会话详情 |
| DELETE | `/api/sessions/{id}` | 删除会话 |

### 系统

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/health` | 健康检查 |
| GET | `/api/stats` | 系统统计 |
| GET | `/api/config` | 获取前端配置 |

## 配置说明

### 后端配置 (.env)

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| DEEPSEEK_API_KEY | DeepSeek API 密钥 | 必填 |
| DEEPSEEK_BASE_URL | DeepSeek API 地址 | https://api.deepseek.com |
| DEEPSEEK_MODEL | 模型名称 | deepseek-chat |
| EMBEDDING_MODEL | 嵌入模型 | BAAI/bge-large-zh-v1.5 |
| EMBEDDING_DEVICE | 嵌入设备 | cpu |
| CHUNK_SIZE | 文档块大小（字符数） | 500 |
| CHUNK_OVERLAP | 块重叠大小 | 50 |
| TOP_K | 检索文档块数 | 5 |
| CHROMA_PERSIST_DIRECTORY | ChromaDB 存储目录 | ./chroma_db |
| UPLOAD_DIR | 上传文件存储目录 | ./uploads |
| MAX_UPLOAD_SIZE | 最大上传文件大小（字节） | 52428800 (50MB) |

### 前端配置 (vite.config.ts)

代理配置将 `/api` 请求转发到 `http://localhost:8000`

## 开发说明

### 依赖版本兼容性

- Python 3.10 - 3.12
- FastAPI 0.109+
- Vue 3.4+
- TypeScript 5.3+

### 依赖安装注意

如果遇到依赖冲突，可以尝试以下命令安装依赖：

```bash
cd backend
pip install -r requirements.txt --upgrade
```

推荐使用虚拟环境以避免依赖冲突：

```bash
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt --upgrade
```

### 热更新

- 后端: `uvicorn --reload`
- 前端: `npm run dev` (Vite HMR)

### Windows 环境

项目提供了 Windows 专用启动脚本：

- `backend/start.bat` - 批处理脚本
- `backend/start-ps.ps1` - PowerShell 脚本

## 系统架构

```
┌─────────────────────────────────────────────────────────────────────┐
│                          用户界面层 (浏览器)                          │
│  ┌─────────────────────────────┐  ┌─────────────────────────────┐  │
│  │      聊天页面 (ChatView)     │  │   文档管理页 (DocumentsView)  │  │
│  │  • 流式消息展示              │  │  • 搜索过滤                  │  │
│  │  • 消息复制/来源跳转        │  │  • 文档预览                  │  │
│  │  • 会话管理                 │  │  • 上传/删除                 │  │
│  └─────────────────────────────┘  └─────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────┐
│                          后端服务层 (FastAPI)                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐             │
│  │  聊天 API    │  │  文档 API    │  │  会话 API    │             │
│  │  /chat/*    │  │  /documents/*│  │  /sessions/* │             │
│  └──────────────┘  └──────────────┘  └──────────────┘             │
│                              │                                     │
│  ┌──────────────────────────┴──────────────────────────────┐       │
│  │                    RAG 服务 (rag_service)               │       │
│  │  • 向量检索  • 提示词构建  • LLM 生成  • 流式输出      │       │
│  └───────────────────────────────────────────────────────┘       │
└─────────────────────────────────────────────────────────────────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    ▼               ▼               ▼
        ┌───────────────────┐ ┌──────────┐ ┌────────────────┐
        │     ChromaDB      │ │ DeepSeek │ │   本地存储     │
        │   (向量数据库)    │ │   API    │ │ (文档/会话)    │
        └───────────────────┘ └──────────┘ └────────────────┘
```

### RAG 工作流程

```
用户提问 ──▶ 向量化 ──▶ 相似度检索 ──▶ 构建提示词 ──▶ DeepSeek 生成 ──▶ 流式返回
     │                            │
     │                            ▼
     │                     ┌─────────────┐
     │                     │  知识库     │
     │                     │  文档块     │
     │                     └─────────────┘
     ▼
返回答案 + 参考来源
```

### 数据流向

1. **文档上传**: PDF/Word/TXT/MD → 文本提取 → 分块 → 向量化 → ChromaDB 存储
2. **问答流程**: 用户问题 → 向量化 → ChromaDB 检索 → 拼接上下文 → DeepSeek → SSE 流式响应

## 许可证

MIT License
