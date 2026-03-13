# E-commerce Smart Agent

**一个基于 LangGraph 的 AI 驱动电商智能代理系统，提供实时对话、订单查询、政策咨询和智能决策能力。**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.128.0-009485)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-1.0.5-green)](https://github.com/langchain-ai/langgraph)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791)](https://www.postgresql.org/)

---

## 📋 目录
- [项目概述](#项目概述)
- [核心功能](#核心功能)
- [技术栈](#技术栈)
- [技术架构](#技术架构)
- [快速开始](#快速开始)
- [部署指南](#部署指南)
- [API 文档](#api-文档)
- [项目结构](#项目结构)

---

## 🎯 项目概述

**E-commerce Smart Agent** 是一个全栈人机协作系统，核心是基于 LangGraph 的 AI 智能代理。该系统能够理解用户意图，通过多步推理流程自动处理电商业务场景，包括：

- **智能对话**：基于 LLM 的自然语言理解和生成
- **实时流式响应**：支持 SSE（Server-Sent Events）流式传输
- **多轮对话**：基于 Redis 的会话状态管理
- **向量检索**：PGVector + Embedding 的语义搜索


---

## ✨ 核心功能

### 1. 智能意图识别与路由

智能代理自动识别用户意图，并将请求路由到不同的处理节点：

| 意图类型 | 描述 | 处理节点 |
|---------|------|---------|
| **POLICY** | 电商政策咨询 | 知识检索 + LLM 生成 |
| **ORDER** | 订单查询和跟踪 | 数据库查询 + AI 总结 |
| **REFUND** | 退款申请和资格检查 | 业务规则引擎 + 人工审核 |
| **OTHER** | 其他通用问题 | LLM 直接回答 |

### 2. 知识库与向量检索

- 内置电商政策知识库，支持语义相似度检索
- 采用 **Qwen Embedding** 模型生成向量表示
- PGVector 高效存储和查询向量数据
- 相似度阈值机制防止无关内容干扰

### 3. 订单查询与管理

- 支持用户订单历史查询
- 订单状态跟踪：待处理 → 已支付 → 已发货 → 已交付
- 与 LLM 集成，提供自然语言订单摘要

### 4. 异步消息处理

- 基于 Celery 的异步任务队列
- 支持长时间运行的业务流程（如退款审核）
- Redis 负责会话 checkpointing 和消息队列

---

## 🛠️ 技术栈

### 后端框架
- **FastAPI** (0.128.0) - 异步 Web 框架，自动生成 OpenAPI 文档
- **Uvicorn** (0.40.0) - 高性能 ASGI 服务器
- **SQLModel** (0.0.31) - SQL 对象关系映射（ORM），结合 Pydantic 和 SQLAlchemy

### AI 与 LLM
- **LangChain** (1.2.3) - LLM 应用框架
- **LangGraph** (1.0.5) - **AI 代理状态机框架**（核心依赖）
- **LangChain-OpenAI** (1.1.7) - OpenAI API 集成
- **LangChain-Community** (0.4.1) - 社区集成工具
- **阿里通义千问** - 支持自定义 LLM 和 Embedding 服务

### 数据库与向量存储
- **PostgreSQL** (16) - 关系型数据库
- **pgvector** (0.4.2) - PostgreSQL 向量扩展，支持 HNSW 压缩索引
- **asyncpg** (0.31.0) - 高性能 PostgreSQL 异步驱动

### 缓存与任务队列
- **Redis** (7+) - 分布式缓存和消息队列
- **Celery** (5.6.2) - 异步任务处理
- **LangGraph Checkpoint (Redis)** (0.3.2) - Agent 会话持久化

### 前端
- **Gradio** (6.3.0) - 低代码 Web 界面框架
- **WebSocket** (14.1) - 实时双向通信

### 安全认证
- **PyJWT** (2.10.1) - JWT 令牌认证
- **Passlib** (1.7.4) - 密码哈希和验证
- **Bcrypt** (3.2.2) - 加密算法

### 数据库迁移
- **Alembic** (1.18.0) - 数据库版本管理

### 其他工具
- **Tenacity** (9.1.2) - 重试机制
- **Pydantic-Settings** (2.12.0) - 配置管理
- **HTTPX** (0.28.1) - 异步 HTTP 客户端

---

## 🏗️ 技术架构

### 系统架构图

```
┌─────────────────────────────────────────────────────────────┐
│                    前端层 (Frontend)                         │
│  ┌─────────────────────────────────────────────────────┐   │
│  │        Gradio Web UI + WebSocket 实时通信            │   │
│  └─────────────────────────────────────────────────────┘   │
└──────────────┬──────────────────────────────────────────────┘
               │ HTTPS/WebSocket
┌──────────────▼──────────────────────────────────────────────┐
│                   FastAPI 应用服务器                         │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  RESTful API                                        │   │
│  │  - /api/v1/chat          (流式对话接口)            │   │
│  │  - /api/v1/status        (系统状态)                │   │
│  │  - /api/v1/auth          (身份认证)                │   │
│  │  - /api/v1/websocket     (实时通信)                │   │
│  └─────────────────────────────────────────────────────┘   │
└──────────────┬──────────────────────────────────────────────┘
               │
       ┌───────┴────────┬────────────────────┐
       │ (3)            │ (2)                │ (1)
┌──────▼──────────┐  ┌──────▼─────────┐ ┌──▼──────────────────┐
│  LangGraph      │  │  数据库层      │ │  缓存与队列层       │
│  AI 代理引擎    │  │  (PostgreSQL)  │ │  (Redis + Celery)   │
│                 │  │                │ │                      │
│ ┌─────────────┐ │  │ ┌────────────┐ │ │ ┌────────────────┐   │
│ │意图识别节点 │ │  │ │用户表      │ │ │ │会话状态存储   │   │
│ │(Intent)     │ │  │ ├────────────┤ │ │ ├────────────────┤   │
│ │             │ │  │ │订单表      │ │ │ │异步任务队列   │   │
│ ├─────────────┤ │  │ ├────────────┤ │ │ ├────────────────┤   │
│ │知识检索节点 │ │  │ │知识库表    │ │ │ │Celery Worker  │   │
│ │(Retrieve)   │ │  │ │(向量存储)  │ │ │ └────────────────┘   │
│ │             │ │  │ │pgvector    │ │ │                      │
│ ├─────────────┤ │  │ └────────────┘ │ │                      │
│ │查询节点     │ │  │                │ │                      │
│ │(Query)      │ │  │ ┌────────────┐ │ │                      │
│ │             │ │  │ │审计日志表  │ │ │                      │
│ ├─────────────┤ │  │ │退款申请表  │ │ │                      │
│ │生成节点     │ │  │ │(关系表)    │ │ │                      │
│ │(Generate)   │ │  │ └────────────┘ │ │                      │
│ │             │ │  │                │ │                      │
│ │输出：       │ │  │ Async ORM:    │ │                      │
│ │- 自然语言   │ │  │ SQLModel +    │ │                      │
│ │  回答       │ │  │ asyncpg       │ │                      │
│ │- 结构化数据 │ │  │                │ │                      │
│ │- 审核标志   │ │  │ 向量检索：    │ │                      │
│ └─────────────┘ │  │ cosine_similarity│ │                      │
└─────────────────┘  └────────────────────┘ └────────────────────┘
```

### AI 代理工作流（LangGraph）

```
                    ┌──────────────┐
                    │   START      │
                    └──────┬───────┘
                           │
                    ┌──────▼───────────┐
                    │ intent_router    │  (意图识别)
                    │ 分析用户输入类型 │
                    └──────┬───────────┘
                           │
              ┌────────────┼────────────┬──────────────┐
              │            │            │              │
         ┌────▼──────┐ ┌──▼────────┐ ┌▼──────────┐ ┌─▼───────────┐
         │ retrieve  │ │query_order│ │handle_   │ │ generate    │
         │ (知识检索)│ │ (订单查询)│ │refund    │ │ (LLM生成)   │
         │           │ │           │ │(退款处理)│ │             │
         └────┬──────┘ └──┬────────┘ └─┬────────┘ └─┬───────────┘
              │           │            │           │
              │           │        ┌───▼─────────┐ │
              │           │        │check_refund │ │
              │           │        │_eligibility │ │
              │           │        │(资格检查)   │ │
              │           │        └───┬─────────┘ │
              │           │            │           │
              │     ┌─────┴────────────┼───────────┘
              │     │                  │
              └──────┼──────┬──────────┘
                     │      │
              ┌──────▼──────┴────────┐
              │ generate (if needed) │
              │ (LLM 生成最终回复)  │
              └──────┬───────────────┘
                     │
              ┌──────▼────────┐
              │      END      │
              └───────────────┘
```

### 数据流与处理步骤

```
1. 用户输入
   ↓
2. FastAPI 路由层 (/api/v1/chat)
   ├─ 用户认证 (JWT Token)
   ├─ 请求验证 (Pydantic Schema)
   └─ 创建会话线程 (thread_id)
   ↓
3. LangGraph 工作流执行
   ├─ [意图识别] ChatOpenAI 分类
   ├─ [条件路由] 根据意图选择处理节点
   ├─ [并行处理]
   │  ├─ 检索: 向量数据库查询相关知识
   │  ├─ 查询: 关系数据库查询订单数据
   │  └─ 审核: 业务规则引擎验证资格
   ├─ [状态管理] Redis Checkpointer 保存会话
   └─ [生成回复] 结合上下文生成自然语言回应
   ↓
4. SSE 流式返回
   └─ 实时推送事件到前端
   ↓
5. Gradio UI 展示
   └─ 用户看到流式更新的回复
```

### 关键技术点

#### 1. **LangGraph 状态机**
- **核心**: AgentState TypedDict 定义 Agent 的完整状态
- **节点**: 6 个处理节点，每个节点都是异步函数
- **路由**: 条件边实现意图路由和流程分支
- **Checkpointing**: Redis 负责持久化中间状态，支持多轮对话

#### 2. **向量检索 (RAG 模式)**

```python
# Embedding 模型（通义千问）
embedding_model = QwenEmbeddings(
    base_url=settings.OPENAI_BASE_URL,
    model="text-embedding-v3",
    dimensions=1024  # 1024 维向量
)

# 相似度计算
similarity = cosine_similarity(query_embedding, doc_embedding)
if similarity > SIMILARITY_THRESHOLD (0.5):
    relevant_docs.append(doc)
```

#### 3. **异步并发处理**
- FastAPI ASGI 支持并发请求
- asyncpg 高性能异步数据库驱动
- Redis 异步客户端管理会话
- Celery Worker 处理后台任务

#### 4. **实时流式响应**

```python
# SSE 流式传输
async def event_generator():
    async for event in app_graph.astream_events(
        initial_state,
        config
    ):
        yield f"data: {json.dumps(event)}\n\n"

return StreamingResponse(
    event_generator(),
    media_type="text/event-stream"
)
```

---

## 🚀 快速开始

### 前置要求

- **Python** 3.10 或更高版本
- **PostgreSQL** 16+（支持 pgvector 扩展）
- **Redis** 7+
- **Docker & Docker Compose**（可选，推荐用于一键部署）

### 环境配置

1. **克隆仓库**

```bash
git clone <repository-url>
cd E-commerce-Smart-Agent-main
```

2. **创建 `.env` 文件**

```bash
# 数据库配置
POSTGRES_USER=postgres
POSTGRES_PASSWORD=your_password
POSTGRES_SERVER=localhost
POSTGRES_DB=knowledge_base
POSTGRES_PORT=5432

# Redis 配置
REDIS_HOST=localhost
REDIS_PORT=6379

# LLM 配置（阿里通义千问 或 OpenAI 兼容的 API）
OPENAI_BASE_URL=https://api.qwenlm.ai/v1
OPENAI_API_KEY=your_api_key
LLM_MODEL=qwen-plus
EMBEDDING_MODEL=text-embedding-v3
EMBEDDING_DIM=1024

# 项目配置
PROJECT_NAME=E-commerce Smart Agent
API_V1_STR=/api/v1

# 安全配置
SECRET_KEY=$(openssl rand -hex 32)
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440

# Celery 配置
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/1
```

3. **创建 Python 虚拟环境**

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

4. **安装依赖**

```bash
pip install -r requirements.txt
```
或使用 Poetry：
```bash
poetry install
```

5. **初始化数据库**

```bash
# 运行迁移脚本
alembic upgrade head

# （可选）导入种子数据
python scripts/seed_data.py
```

6. **启动服务**

```bash
# 终端 1: FastAPI 服务器
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# 终端 2: Celery Worker（异步任务处理）
celery -A app.celery_app worker --loglevel=info

# 终端 3: 启动前端 (可选)
python app/frontend/customer_ui.py
```

7. **访问系统**

- **API 文档**: http://localhost:8000/docs (Swagger UI)
- **Gradio UI**: http://localhost:7860

---

## 📦 部署指南

### Docker Compose 一键部署（推荐）

```bash
# 构建和启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f app

# 停止服务
docker-compose down

# 清理所有数据
docker-compose down -v
```

**服务映射**：
- PostgreSQL: `localhost:5432`
- Redis: `localhost:6379`
- FastAPI: `localhost:8000`
- Gradio UI: `localhost:7860`

### 手动部署（生产环境）

#### 1. PostgreSQL 设置

```bash
# 使用 Docker 运行 pgvector 镜像
docker run -d \
  --name postgres \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=<password> \
  -e POSTGRES_DB=knowledge_base \
  -p 5432:5432 \
  -v postgres_data:/var/lib/postgresql/data \
  pgvector/pgvector:pg16

# 创建向量索引（可选，提高性能）
psql -U postgres -d knowledge_base << EOF
CREATE INDEX ON knowledge_chunks USING hnsw (embedding vector_cosine_ops);
EOF
```

#### 2. Redis 设置

```bash
# 使用 Docker 运行 Redis
docker run -d \
  --name redis \
  -p 6379:6379 \
  -v redis_data:/data \
  redis:7-alpine \
  redis-server --appendonly yes

# 验证连接
redis-cli ping
```

#### 3. 应用部署

```bash
# 使用 Gunicorn + Uvicorn (生产环境)
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000

# 或使用 Systemd 服务管理
sudo cat > /etc/systemd/system/ecommerce-agent.service << EOF
[Unit]
Description=E-commerce Smart Agent
After=network.target

[Service]
Type=notify
User=www-data
WorkingDirectory=/opt/ecommerce-agent
ExecStart=uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=on-failure

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl start ecommerce-agent
sudo systemctl enable ecommerce-agent
```

#### 4. Celery Worker 部署

```bash
# 使用 Supervisor 管理 Celery Worker
sudo apt-get install supervisor

sudo cat > /etc/supervisor/conf.d/celery.conf << EOF
[program:celery-worker]
command=celery -A app.celery_app worker --loglevel=info --concurrency=4
directory=/opt/ecommerce-agent
user=www-data
autostart=true
autorestart=true
EOF

sudo supervisorctl reread
sudo supervisorctl update
```

#### 5. Nginx 代理配置

```nginx
upstream fastapi {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name your-domain.com;

    client_max_body_size 10M;

    location / {
        proxy_pass http://fastapi;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # WebSocket 支持
    location /api/v1/chat {
        proxy_pass http://fastapi;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }
}
```

---

## 📚 API 文档

### 聊天接口 (核心)

**请求**:
```
POST /api/v1/chat

Headers:
  Authorization: Bearer <JWT_TOKEN>
  Content-Type: application/json

Body:
{
  "question": "我想查询我的订单状态",
  "thread_id": "user_123_session_001"
}
```

**响应** (Server-Sent Events):
```
data: {"event": "on_llm_start", "data": {...}}
data: {"event": "on_llm_end", "data": {"content": "..."}}
data: {"event": "on_chain_end", "data": {"answer": "..."}}
```

### 状态检查接口

```
GET /api/v1/status

Response:
{
  "status": "healthy",
  "version": "v4.0",
  "features": [...]
}
```

更多 API 详情请访问 **Swagger UI**: `http://localhost:8000/docs`

---

## 📁 项目结构

```
E-commerce-Smart-Agent-main/
├── README.md                    # 项目文档
├── pyproject.toml              # Poetry 依赖配置
├── docker-compose.yaml         # Docker 编排
├── alembic.ini                 # 数据库迁移配置
├── .env.example                # 环境变量示例
│
├── app/
│   ├── main.py                 # FastAPI 应用入口
│   ├── celery_app.py          # Celery 配置
│   │
│   ├── api/v1/                 # API 路由层
│   │   ├── chat.py             # 聊天接口 (SSE 流式)
│   │   ├── auth.py             # 认证接口
│   │   ├── status.py           # 状态检查
│   │   ├── websocket.py        # WebSocket 实时通信
│   │   ├── schemas.py          # Pydantic 数据模型
│   │   └── admin.py            # 管理员接口
│   │
│   ├── graph/                  # LangGraph AI 代理核心
│   │   ├── workflow.py         # 状态机工作流定义
│   │   ├── state.py            # Agent 状态定义
│   │   ├── nodes.py            # Agent 处理节点实现
│   │   │   ├── intent_router   # 意图识别节点
│   │   │   ├── retrieve        # 知识检索节点
│   │   │   ├── query_order     # 订单查询节点
│   │   │   ├── handle_refund   # 退款处理节点
│   │   │   ├── check_refund_eligibility
│   │   │   └── generate        # LLM 回复生成节点
│   │   └── tools.py            # Agent 工具函数
│   │
│   ├── models/                 # SQLModel 数据模型
│   │   ├── user.py             # 用户表
│   │   ├── order.py            # 订单表
│   │   ├── knowledge.py        # 知识库 (向量存储)
│   │   ├── message.py          # 消息历史
│   │   ├── refund.py           # 退款申请
│   │   ├── audit.py            # 审计日志
│   │   └── __init__.py
│   │
│   ├── core/                   # 核心配置与工具
│   │   ├── config.py           # 环境变量和设置
│   │   ├── database.py         # 数据库连接和初始化
│   │   └── security.py         # 身份认证和授权
│   │
│   ├── services/               # 业务逻辑服务层
│   │   └── refund_service.py   # 退款业务规则引擎
│   │
│   ├── tasks/                  # Celery 异步任务
│   │   └── refund_tasks.py     # 退款审核任务
│   │
│   ├── frontend/               # 前端界面
│   │   ├── customer_ui.py      # Gradio 客户界面
│   │   └── admin_dashboard.py  # 管理员后台
│   │
│   ├── websocket/              # WebSocket 实时通信
│   │   └── manager.py          # 连接管理器
│   │
│   └── __init__.py
│
├── migrations/                 # Alembic 数据库迁移
│   ├── versions/               # 迁移脚本
│   ├── env.py                  # 迁移环境配置
│   └── alembic.ini
│
├── scripts/                    # 工具脚本
│   ├── seed_data.py            # 种子数据导入
│   ├── seed_large_data.py      # 大规模数据生成
│   └── verify_db.py            # 数据库验证
│
├── test/                       # 单元测试和集成测试
│   ├── test_api_complete.py
│   ├── test_v4_complete.py
│   └── ...
│
└── requirements.txt            # 依赖列表（可选）
```

---

## 🧠 AI 代理深度解析

### AgentState 数据结构

```python
class AgentState(TypedDict):
    # 输入
    question: str              # 用户问题
    user_id: int              # 用户 ID
    thread_id: str            # 会话线程
    
    # 中间处理
    intent: Optional[str]                    # 识别的意图
    context: List[str]                       # 检索到的知识
    order_data: Optional[dict]               # 查询到的订单
    
    # 历史和消息
    history: Annotated[List[dict], operator.add]  # 多轮对话历史
    messages: Annotated[List[dict], operator.add] # 消息列表
    
    # 审核流程
    audit_required: bool                     # 是否需要人工审核
    audit_log_id: Optional[int]              # 审计日志 ID
    
    # 输出
    answer: str                              # 最终回复
```

### 节点执行流程

#### 1. intent_router - 意图识别

```python
async def intent_router(state: AgentState) -> dict:
    """
    使用 ChatOpenAI 识别用户意图
    - 分析问题关键词和语义
    - 返回: "POLICY" | "ORDER" | "REFUND" | "OTHER"
    """
    prompt = ChatPromptTemplate.from_messages([
        ("system", "你是意图识别专家..."),
        ("human", "{question}")
    ])
    result = await llm.ainvoke(prompt)
    return {"intent": result.content}
```

#### 2. retrieve - 知识检索

```python
async def retrieve(state: AgentState) -> dict:
    """
    向量相似度检索知识库
    - 将问题转换为向量
    - 计算与知识库文档的余弦相似度
    - 筛选相似度 > 0.5 的文档
    """
    query_embedding = await embedding_model.aembed_query(state["question"])
    
    # 向量数据库查询
    similar_docs = await db_session.execute(
        select(KnowledgeChunk).where(
            KnowledgeChunk.embedding.cosine_distance(query_embedding) < 0.5
        )
    )
    return {"context": [doc.content for doc in similar_docs]}
```

#### 3. query_order - 订单查询

```python
async def query_order(state: AgentState) -> dict:
    """
    从关系数据库查询用户订单
    - 关联订单表和用户表
    - 返回结构化订单数据
    """
    user_orders = await db_session.execute(
        select(Order)
        .where(Order.user_id == state["user_id"])
        .order_by(Order.created_at.desc())
    )
    return {"order_data": [o.model_dump() for o in user_orders]}
```

#### 4. handle_refund - 退款处理

```python
async def handle_refund(state: AgentState) -> dict:
    """
    处理退款申请
    - 验证订单有效性
    - 检查退款资格
    - 创建退款申请记录
    """
    # 创建退款申请
    refund_app = RefundApplication(
        order_id=order.id,
        reason=RefundReason.OTHER,
        amount=order.total_amount,
        status=RefundStatus.PENDING
    )
    return {"refund_flow_active": True}
```

#### 5. generate - LLM 回复生成

```python
async def generate(state: AgentState) -> dict:
    """
    结合所有上下文生成最终回复
    - 输入: 问题、意图、检索到的知识、查询数据
    - 输出: 自然语言回答
    """
    context_str = "\n".join(state.get("context", []))
    order_str = json.dumps(state.get("order_data", {}), ensure_ascii=False)
    
    prompt = PROMPT_TEMPLATE.format(
        question=state["question"],
        context=context_str,
        order_info=order_str
    )
    
    response = await llm.ainvoke(prompt)
    return {"answer": response.content}
```

### 工作流编译与执行

```python
# 编译为可执行图
compiled_graph = workflow.compile(
    checkpointer=AsyncRedisSaver(redis_url=settings.REDIS_URL)
)

# 流式执行
async for event in compiled_graph.astream_events(
    input={"question": "...", "user_id": 123},
    config={"configurable": {"thread_id": "user_123_session_1"}}
):
    # 流式推送事件到前端
    yield f"data: {json.dumps(event)}\n\n"
```

---

## 🧪 测试

```bash
# 运行所有测试
pytest test/ -v

# 运行特定测试
pytest test/test_v4_complete.py -v

# 生成覆盖率报告
pytest test/ --cov=app --cov-report=html
```

---

## 📊 性能指标

| 指标 | 值 | 说明 |
|------|-----|------|
| **并发请求** | 100+ | Uvicorn 异步处理 |
| **向量检索** | <100ms | pgvector HNSW 索引 |
| **LLM 响应** | 1-5s | 流式传输降低感知延迟 |
| **会话持久化** | <50ms | Redis Checkpointer |
| **异步任务** | 秒级 | Celery Worker 处理 |

---

## 🔐 安全最佳实践

1. **环境变量隔离**: 不提交 `.env` 文件到版本控制
2. **JWT 认证**: 所有 API 端点需要有效的 JWT 令牌
3. **数据库密码**: 使用强密码和 `openssl rand -hex 32` 生成密钥
4. **HTTPS**: 生产环境使用 SSL/TLS 证书
5. **速率限制**: 实现 API 限流防止滥用（可选）
6. **日志审计**: 所有操作记录在 audit_log 表

---

## 🐛 故障排查

### PostgreSQL 连接失败

```bash
# 检查 PostgreSQL 是否运行
docker ps | grep postgres

# 测试连接
psql -U postgres -h localhost -d knowledge_base
```

### Redis 连接失败

```bash
# 检查 Redis 是否运行
docker ps | grep redis

# 测试连接
redis-cli ping
```

### 向量检索返回空结果

```bash
# 检查是否安装了 pgvector 扩展
psql -U postgres -d knowledge_base << EOF
CREATE EXTENSION IF NOT EXISTS vector;
SELECT * FROM pg_extension WHERE extname = 'vector';
EOF

# 重新导入知识库
python scripts/seed_data.py
```

### Celery Worker 无法处理任务

```bash
# 检查 Worker 日志
docker-compose logs celery_worker

# 重启 Worker
docker-compose restart celery_worker
```




---

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

---

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

