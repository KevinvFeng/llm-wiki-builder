#!/bin/bash

echo "启动领域知识构建系统..."

# 检查Python和Node.js是否已安装
if ! command -v python3 &> /dev/null; then
    echo "错误: 未安装Python3，请先安装Python3"
    exit 1
fi

if ! command -v node &> /dev/null; then
    echo "错误: 未安装Node.js，请先安装Node.js"
    exit 1
fi

# 启动后端
echo "启动后端服务..."
cd backend

if [ ! -f "venv" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
fi

source venv/bin/activate

if [ ! -f "requirements_installed" ]; then
    echo "安装Python依赖..."
    pip install -r requirements.txt
    touch requirements_installed
fi

# 初始化数据库
python -c "
from services.document_service import DocumentService
import asyncio

async def init():
    service = DocumentService()
    await service.init_db()
    print('数据库初始化完成')

asyncio.run(init())
"

# 启动后端服务
export $(cat .env | xargs)
nohup uvicorn main:app --host 0.0.0.0 --port 8000 --reload > backend.log 2>&1 &
echo "后端服务已启动在 http://localhost:8000"
cd ..

# 启动前端
echo "启动前端服务..."
cd frontend

if [ ! -d "node_modules" ]; then
    echo "安装前端依赖..."
    npm install
fi

nohup npm start > frontend.log 2>&1 &
echo "前端服务已启动在 http://localhost:3000"
cd ..

echo ""
echo "系统启动完成！"
echo "前端: http://localhost:3000"
echo "后端API: http://localhost:8000"
echo "后端文档: http://localhost:8000/docs"
echo ""
echo "查看日志:"
echo "后端日志: tail -f backend/backend.log"
echo "前端日志: tail -f frontend/frontend.log"
echo ""
echo "停止服务:"
echo "后端: pkill -f 'uvicorn main:app'"
echo "前端: pkill -f 'npm start'"