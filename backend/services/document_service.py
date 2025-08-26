from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.future import select
from typing import List, Optional
import json
import asyncio
from datetime import datetime

from models.document import Document, Base
from .llm_service import LLMService

class DocumentService:
    def __init__(self):
        self.database_url = "sqlite+aiosqlite:///./knowledge.db"
        self.engine = create_async_engine(self.database_url, echo=True)
        self.async_session = sessionmaker(
            self.engine, class_=AsyncSession, expire_on_commit=False
        )
        self.llm_service = LLMService()
    
    async def init_db(self):
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    
    async def create_document(self, topic: str, description: str = "", parent_id: str = None) -> Document:
        async with self.async_session() as session:
            document = Document(
                title=topic,
                description=description,
                parent_id=parent_id
            )
            session.add(document)
            await session.commit()
            await session.refresh(document)
            
            # 在后台生成内容
            asyncio.create_task(self._generate_document_content(document.id))
            
            return document
    
    async def _generate_document_content(self, document_id: str):
        async with self.async_session() as session:
            result = await session.execute(select(Document).where(Document.id == document_id))
            document = result.scalar_one_or_none()
            if not document:
                return
            
            parent_context = ""
            if document.parent_id:
                parent_result = await session.execute(select(Document).where(Document.id == document.parent_id))
                parent_doc = parent_result.scalar_one_or_none()
                if parent_doc and parent_doc.content:
                    parent_context = parent_doc.content
            
            content_parts = []
            async for chunk in self.llm_service.generate_content_stream(
                topic=document.title,
                description=document.description,
                parent_context=parent_context
            ):
                content_parts.append(chunk)
                document.content = "".join(content_parts)
                document.updated_at = datetime.utcnow()
                await session.commit()
            
            # 提取关键词用于扩展
            keywords = await self.llm_service.extract_keywords(document.content)
            document.keywords = json.dumps(keywords)
            document.is_complete = True
            document.updated_at = datetime.utcnow()
            await session.commit()
    
    async def get_document(self, document_id: str) -> Optional[dict]:
        async with self.async_session() as session:
            result = await session.execute(select(Document).where(Document.id == document_id))
            document = result.scalar_one_or_none()
            if document:
                doc_dict = document.to_dict()
                
                # 获取子文档
                children_result = await session.execute(
                    select(Document).where(Document.parent_id == document_id)
                )
                children = children_result.scalars().all()
                doc_dict["children"] = [child.to_dict() for child in children]
                
                return doc_dict
            return None
    
    async def get_all_documents(self) -> List[dict]:
        async with self.async_session() as session:
            result = await session.execute(select(Document))
            documents = result.scalars().all()
            return [doc.to_dict() for doc in documents]
    
    async def update_document(self, document_id: str, content: str, title: str) -> Optional[dict]:
        async with self.async_session() as session:
            result = await session.execute(select(Document).where(Document.id == document_id))
            document = result.scalar_one_or_none()
            if not document:
                return None
            
            document.title = title
            document.content = content
            document.updated_at = datetime.utcnow()
            
            # 重新提取关键词
            keywords = await self.llm_service.extract_keywords(content)
            document.keywords = json.dumps(keywords)
            
            await session.commit()
            await session.refresh(document)
            return document.to_dict()
    
    async def expand_document(self, document_id: str, keyword: str) -> Document:
        async with self.async_session() as session:
            result = await session.execute(select(Document).where(Document.id == document_id))
            source_doc = result.scalar_one_or_none()
            if not source_doc:
                raise ValueError("源文档不存在")
            
            # 检查是否已存在该关键词的文档（平级目录，parent_id为None）
            existing_result = await session.execute(
                select(Document).where(
                    Document.parent_id.is_(None),
                    Document.title == keyword
                )
            )
            existing_doc = existing_result.scalar_one_or_none()
            if existing_doc:
                return existing_doc
            
            new_document = Document(
                title=keyword,
                parent_id=None  # 平级目录结构
            )
            session.add(new_document)
            await session.commit()
            await session.refresh(new_document)
            
            # 在后台生成扩展内容，使用源文档内容作为上下文
            asyncio.create_task(self._generate_expanded_content(new_document.id, source_doc.content))
            
            return new_document
    
    async def _generate_expanded_content(self, document_id: str, parent_context: str):
        async with self.async_session() as session:
            result = await session.execute(select(Document).where(Document.id == document_id))
            document = result.scalar_one_or_none()
            if not document:
                return
            
            content_parts = []
            async for chunk in self.llm_service.expand_keyword(
                keyword=document.title,
                parent_context=parent_context
            ):
                content_parts.append(chunk)
                document.content = "".join(content_parts)
                document.updated_at = datetime.utcnow()
                await session.commit()
            
            # 提取关键词用于进一步扩展
            keywords = await self.llm_service.extract_keywords(document.content)
            document.keywords = json.dumps(keywords)
            document.is_complete = True
            document.updated_at = datetime.utcnow()
            await session.commit()
    
    async def get_document_hierarchy(self, document_id: str = None) -> dict:
        async with self.async_session() as session:
            if document_id:
                result = await session.execute(select(Document).where(Document.id == document_id))
                root = result.scalar_one_or_none()
                if not root:
                    return {}
            else:
                result = await session.execute(
                    select(Document).where(Document.parent_id.is_(None))
                )
                root = result.scalar_one_or_none()
                if not root:
                    return {}
            
            async def build_tree(doc):
                tree = doc.to_dict()
                children_result = await session.execute(
                    select(Document).where(Document.parent_id == doc.id)
                )
                children = children_result.scalars().all()
                tree["children"] = [await build_tree(child) for child in children]
                return tree
            
            return await build_tree(root)