# app/models/knowledge.py
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from sqlmodel import SQLModel, Field, Column, JSON
from pgvector.sqlalchemy import Vector
from sqlalchemy import Index, text
from pydantic import ConfigDict
#用 SQLModel 定义一个数据库表模型，用来存储“知识块
# 引入配置
from app.core.config import settings 

class KnowledgeChunk(SQLModel, table=True):
    #表示数据库里的一张表，表名是 knowledge_chunks，映射成数据库表
    __tablename__ = "knowledge_chunks" #type: ignore
    
    # 动态获取维度用于 HNSW 索引参数
    #给数据库表添加额外配置。这里加的是一个索引
    __table_args__ = (
        Index(
            "ix_knowledge_chunks_embedding", #索引名
            text("embedding vector_cosine_ops"),#索引针对的是 embedding 列，给 embedding 列建立索引，并使用 vector_cosine_ops 操作符类
            postgresql_using="hnsw", #
            postgresql_with={"m": 16, "ef_construction": 64} #这是 HNSW 的构建参数，m=16 表示每个节点连接的邻居数量，ef_construction=64 表示构建索引时的搜索深度
        ),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    content: str = Field(index=False)

    # 从 Config 读取维度
    # 注意：SQLAlchemy 在定义类时就会执行 Vector(dim)，
    # 所以 settings.EMBEDDING_DIM 必须在此时就是可用的整数。
    embedding: List[float] = Field(
        sa_column=Column(Vector(settings.EMBEDDING_DIM)) 
    )

    source: str = Field(index=True) #表示这个字段加普通数据库索引
    meta_data: Dict[str, Any] = Field(default={}, sa_column=Column(JSON))#定义一个字典字段 meta_data，默认值是空字典，并在数据库中保存为 JSON 类型
    is_active: bool = Field(default=True, index=True)

    created_at: datetime = Field(
        # replace(tzinfo=None) 会移除时区信息，但保留 UTC 的时间数值
        default_factory=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        sa_column_kwargs={"server_default": text("CURRENT_TIMESTAMP")}
    )

    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        sa_column_kwargs={
            "server_default": text("CURRENT_TIMESTAMP"),
            "onupdate": text("CURRENT_TIMESTAMP")
        }
    )

    model_config = {"arbitrary_types_allowed": True} #配置模型，允许出现“任意类型”
        