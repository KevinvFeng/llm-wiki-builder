#!/bin/bash

echo "🔧 修复项目问题..."

# 确保我们在项目根目录
cd "$(dirname "$0")"

echo "📦 安装缺失的依赖..."
cd backend
source venv/bin/activate
pip install aiosqlite

echo "🗄️  初始化数据库..."
python -c "
from services.document_service import DocumentService
import asyncio

async def init():
    service = DocumentService()
    await service.init_db()
    print('✅ 数据库初始化完成')

asyncio.run(init())
"

echo "🔄 重启后端服务..."
pkill -f "uvicorn main:app"
nohup uvicorn main:app --host 0.0.0.0 --port 8000 --reload > backend.log 2>&1 &

echo "⏳ 等待服务启动..."
sleep 3

echo "✅ 修复完成！"
echo "后端日志: tail -f backend/backend.log"
echo "前端日志: tail -f frontend/frontend.log"
echo "访问: http://localhost:3000"