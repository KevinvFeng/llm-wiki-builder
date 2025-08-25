from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid
import json

from models.user import User, Domain, TokenLog
from models.document import Document

class UserService:
    def __init__(self):
        self.database_url = "sqlite+aiosqlite:///./knowledge.db"
        self.engine = create_async_engine(self.database_url, echo=True)
        self.async_session = sessionmaker(
            self.engine, class_=AsyncSession, expire_on_commit=False
        )
    
    async def init_db(self):
        from models.user import Base as UserBase
        from models.document import Base as DocumentBase
        async with self.engine.begin() as conn:
            await conn.run_sync(UserBase.metadata.create_all)
            await conn.run_sync(DocumentBase.metadata.create_all)
    
    async def create_or_update_user(self, openid: str, nickname: str = None, avatar_url: str = None) -> User:
        """创建或更新用户"""
        async with self.async_session() as session:
            result = await session.execute(select(User).where(User.openid == openid))
            user = result.scalar_one_or_none()
            
            if user:
                # 更新用户信息
                user.nickname = nickname or user.nickname
                user.avatar_url = avatar_url or user.avatar_url
                user.updated_at = datetime.utcnow()
            else:
                # 创建新用户
                user = User(
                    openid=openid,
                    nickname=nickname,
                    avatar_url=avatar_url,
                    tokens=10  # 初始10个token
                )
                session.add(user)
            
            await session.commit()
            await session.refresh(user)
            return user
    
    async def get_user_by_openid(self, openid: str) -> Optional[User]:
        """根据openid获取用户"""
        async with self.async_session() as session:
            result = await session.execute(select(User).where(User.openid == openid))
            return result.scalar_one_or_none()
    
    async def get_user_by_id(self, user_id: str) -> Optional[User]:
        """根据ID获取用户"""
        async with self.async_session() as session:
            result = await session.execute(select(User).where(User.id == user_id))
            return result.scalar_one_or_none()
    
    async def create_domain(self, user_id: str, name: str, description: str = "") -> Domain:
        """创建领域"""
        async with self.async_session() as session:
            domain = Domain(
                user_id=user_id,
                name=name,
                description=description
            )
            session.add(domain)
            await session.commit()
            await session.refresh(domain)
            return domain
    
    async def get_user_domains(self, user_id: str) -> List[Dict[str, Any]]:
        """获取用户的所有领域"""
        async with self.async_session() as session:
            result = await session.execute(
                select(Domain).where(Domain.user_id == user_id).order_by(Domain.created_at.desc())
            )
            domains = result.scalars().all()
            return [domain.to_dict() for domain in domains]
    
    async def get_active_domain(self, user_id: str) -> Optional[Domain]:
        """获取用户的活跃领域"""
        async with self.async_session() as session:
            result = await session.execute(
                select(Domain).where(Domain.user_id == user_id, Domain.is_active == True)
            )
            return result.scalar_one_or_none()
    
    async def set_active_domain(self, user_id: str, domain_id: str) -> bool:
        """设置用户的活跃领域"""
        async with self.async_session() as session:
            # 先取消所有活跃领域
            await session.execute(
                select(Domain).where(Domain.user_id == user_id, Domain.is_active == True)
            )
            
            # 设置新的活跃领域
            result = await session.execute(
                select(Domain).where(Domain.id == domain_id, Domain.user_id == user_id)
            )
            domain = result.scalar_one_or_none()
            
            if domain:
                domain.is_active = True
                await session.commit()
                return True
            return False
    
    async def consume_tokens(self, user_id: str, amount: int, description: str = None, document_id: str = None) -> bool:
        """消耗用户token"""
        async with self.async_session() as session:
            result = await session.execute(select(User).where(User.id == user_id))
            user = result.scalar_one_or_none()
            
            if not user or user.tokens < amount:
                return False
            
            # 扣除token
            user.tokens -= amount
            
            # 记录日志
            log = TokenLog(
                user_id=user_id,
                operation="consume",
                amount=-amount,
                description=description,
                document_id=document_id
            )
            session.add(log)
            
            await session.commit()
            return True
    
    async def recharge_tokens(self, user_id: str, amount: int, description: str = None) -> None:
        """为用户充值token"""
        async with self.async_session() as session:
            result = await session.execute(select(User).where(User.id == user_id))
            user = result.scalar_one_or_none()
            
            if user:
                user.tokens += amount
                
                # 记录日志
                log = TokenLog(
                    user_id=user_id,
                    operation="recharge",
                    amount=amount,
                    description=description
                )
                session.add(log)
                
                await session.commit()
    
    async def get_tokens(self, user_id: str) -> int:
        """获取用户token数量"""
        async with self.async_session() as session:
            result = await session.execute(select(User.tokens).where(User.id == user_id))
            return result.scalar_one() or 0
    
    async def get_token_history(self, user_id: str) -> List[Dict[str, Any]]:
        """获取用户token历史"""
        async with self.async_session() as session:
            result = await session.execute(
                select(TokenLog).where(TokenLog.user_id == user_id).order_by(TokenLog.created_at.desc())
            )
            logs = result.scalars().all()
            return [{
                "id": log.id,
                "operation": log.operation,
                "amount": log.amount,
                "description": log.description,
                "created_at": log.created_at.isoformat()
            } for log in logs]
    
    async def get_domain_documents(self, domain_id: str) -> List[Dict[str, Any]]:
        """获取领域下的所有文档"""
        async with self.async_session() as session:
            result = await session.execute(
                select(Document).where(Document.domain_id == domain_id).order_by(Document.created_at.desc())
            )
            documents = result.scalars().all()
            return [doc.to_dict() for doc in documents]