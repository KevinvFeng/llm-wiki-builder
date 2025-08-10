from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
import asyncio
import json
from datetime import datetime
import os
from dotenv import load_dotenv

from services.llm_service import LLMService
from services.document_service import DocumentService
from services.export_service import ExportService

load_dotenv()

app = FastAPI(title="领域知识构建API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

llm_service = LLMService()
document_service = DocumentService()
export_service = ExportService()

class KnowledgeRequest(BaseModel):
    topic: str
    description: str = ""
    parent_id: Optional[str] = None

class DocumentUpdateRequest(BaseModel):
    content: str
    title: str

@app.get("/")
async def root():
    return {"message": "领域知识构建API服务已启动"}

@app.post("/api/knowledge/generate")
async def generate_knowledge(request: KnowledgeRequest):
    try:
        document = await document_service.create_document(
            topic=request.topic,
            description=request.description,
            parent_id=request.parent_id
        )
        return {"document_id": document.id, "status": "generating"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/documents")
async def get_documents():
    documents = await document_service.get_all_documents()
    return {"documents": documents}

@app.get("/api/documents/{document_id}")
async def get_document(document_id: str):
    document = await document_service.get_document(document_id)
    if not document:
        raise HTTPException(status_code=404, detail="文档不存在")
    return document

@app.put("/api/documents/{document_id}")
async def update_document(document_id: str, request: DocumentUpdateRequest):
    try:
        document = await document_service.update_document(
            document_id=document_id,
            content=request.content,
            title=request.title
        )
        return document
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

from pydantic import BaseModel

class ExpandRequest(BaseModel):
    keyword: str

@app.post("/api/documents/{document_id}/expand")
async def expand_document(document_id: str, request: ExpandRequest):
    try:
        new_document = await document_service.expand_document(
            document_id=document_id,
            keyword=request.keyword
        )
        return {"document_id": new_document.id, "status": "expanding"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/export/obsidian")
async def export_obsidian():
    try:
        zip_path = await export_service.export_to_obsidian()
        return {"download_url": f"/api/download/{zip_path}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/download/{filename}")
async def download_file(filename: str):
    file_path = f"exports/{filename}"
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="文件不存在")
    
    from fastapi.responses import FileResponse
    return FileResponse(file_path, filename=filename, media_type='application/zip')

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()

@app.websocket("/ws/{document_id}")
async def websocket_endpoint(websocket: WebSocket, document_id: str):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message["type"] == "generate":
                async for chunk in llm_service.generate_content_stream(
                    topic=message["topic"],
                    description=message.get("description", "")
                ):
                    await manager.send_personal_message(
                        json.dumps({"type": "chunk", "content": chunk}),
                        websocket
                    )
                
                await manager.send_personal_message(
                    json.dumps({"type": "complete"}),
                    websocket
                )
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)