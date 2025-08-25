from typing import List, Optional, Dict, Any
from datetime import datetime
import asyncio

from services.multi_llm_service import MultiLLMService
from services.user_service import UserService
from services.export_service import ExportService

class ProductService:
    def __init__(self):
        self.llm_service = MultiLLMService()
        self.user_service = UserService()
        self.document_service = UserService()  # 重命名避免冲突
        self.export_service = ExportService()
    
    async def init_db(self):
        """初始化数据库"""
        await self.user_service.init_db()
    
    async def get_available_models(self) -> List[Dict[str, Any]]:
        """获取可用的模型列表"""
        return self.llm_service.get_available_providers()
    
    async def generate_document(
        self,
        user_id: str,
        domain_id: str,
        topic: str,
        description: str = "",
        parent_id: Optional[str] = None,
        model_provider: str = "deepseek",
        model_type: str = "reasoner"
    ) -> Dict[str, Any]:
        """生成领域文档"""
        # 检查用户token
        user = await self.user_service.get_user_by_id(user_id)
        if not user or user.tokens < 1:
            return {"error": "token不足，请充值", "code": "INSUFFICIENT_TOKENS"}
        
        # 检查领域权限
        domain = await self.user_service.get_user_by_id(user_id)
        if not domain:
            return {"error": "领域不存在或无权限", "code": "INVALID_DOMAIN"}
        
        # 创建文档
        document = await self.document_service.create_document(
            topic=topic,
            description=description,
            parent_id=parent_id,
            domain_id=domain_id,
            model_provider=model_provider,
            model_type=model_type
        )
        
        # 扣除token
        await self.user_service.consume_tokens(
            user_id=user_id,
            amount=1,
            description=f"生成文档: {topic}",
            document_id=document.id
        )
        
        # 异步生成内容
        asyncio.create_task(self._generate_document_content(
            document_id=document.id,
            topic=topic,
            description=description,
            parent_context="",
            provider=model_provider,
            model_type=model_type
        ))
        
        return {
            "document_id": document.id,
            "status": "generating",
            "tokens_left": user.tokens - 1
        }
    
    async def expand_document(
        self,
        user_id: str,
        document_id: str,
        keyword: str,
        model_provider: str = "deepseek",
        model_type: str = "reasoner"
    ) -> Dict[str, Any]:
        """扩展关键词"""
        # 检查用户token
        user = await self.user_service.get_user_by_id(user_id)
        if not user or user.tokens < 1:
            return {"error": "token不足，请充值", "code": "INSUFFICIENT_TOKENS"}
        
        # 检查文档权限
        document = await self.document_service.get_document(document_id)
        if not document:
            return {"error": "文档不存在", "code": "DOCUMENT_NOT_FOUND"}
        
        # 检查领域权限
        domain = await self.user_service.get_user_by_id(user_id)
        if not domain:
            return {"error": "无权限访问此文档", "code": "ACCESS_DENIED"}
        
        # 创建扩展文档
        new_document = await self.document_service.expand_document(
            document_id=document_id,
            keyword=keyword,
            model_provider=model_provider,
            model_type=model_type
        )
        
        # 扣除token
        await self.user_service.consume_tokens(
            user_id=user_id,
            amount=1,
            description=f"扩展关键词: {keyword}",
            document_id=new_document.id
        )
        
        return {
            "document_id": new_document.id,
            "status": "expanding",
            "tokens_left": user.tokens - 1
        }
    
    async def export_domain_obsidian(
        self,
        user_id: str,
        domain_id: str
    ) -> Dict[str, Any]:
        """导出指定领域的Obsidian格式"""
        # 检查权限
        domain = await self.user_service.get_user_by_id(user_id)
        if not domain or domain.id != domain_id:
            return {"error": "无权限导出此领域", "code": "ACCESS_DENIED"}
        
        # 获取领域文档
        documents = await self.user_service.get_domain_documents(domain_id)
        
        if not documents:
            return {"error": "该领域暂无文档", "code": "NO_DOCUMENTS"}
        
        # 导出
        zip_path = await self.export_service.export_domain_to_obsidian(domain_id)
        
        return {
            "download_url": f"/api/download/{zip_path}",
            "document_count": len(documents)
        }
    
    async def get_user_tokens(self, user_id: str) -> int:
        """获取用户token数量"""
        return await self.user_service.get_tokens(user_id)
    
    async def get_user_domains(self, user_id: str) -> List[Dict[str, Any]]:
        """获取用户领域列表"""
        return await self.user_service.get_user_domains(user_id)
    
    async def create_domain(self, user_id: str, name: str, description: str = "") -> Dict[str, Any]:
        """创建新领域"""
        domain = await self.user_service.create_domain(user_id, name, description)
        return domain.to_dict()
    
    async def set_active_domain(self, user_id: str, domain_id: str) -> bool:
        """设置活跃领域"""
        return await self.user_service.set_active_domain(user_id, domain_id)
    
    async def get_active_domain(self, user_id: str) -> Optional[Dict[str, Any]]:
        """获取用户活跃领域"""
        domain = await self.user_service.get_active_domain(user_id)
        return domain.to_dict() if domain else None