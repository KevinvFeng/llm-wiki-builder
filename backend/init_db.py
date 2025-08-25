import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from models.base import Base
from models.document import Document
from models.user import User, Domain, TokenLog
import os

async def init_database():
    """初始化数据库"""
    database_url = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./knowledge.db")
    engine = create_async_engine(database_url, echo=True)
    
    async with engine.begin() as conn:
        print("正在创建数据库表...")
        await conn.run_sync(Base.metadata.create_all)
        print("数据库表创建完成！")
    
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(init_database())