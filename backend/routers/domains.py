from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional

from services.user_service import UserService

router = APIRouter(prefix="/api/domains", tags=["domains"])

user_service = UserService()

class DomainCreate(BaseModel):
    name: str
    description: str = ""

class DomainResponse(BaseModel):
    id: str
    name: str
    description: str
    is_active: bool
    created_at: str
    document_count: int = 0

class DomainUpdate(BaseModel):
    name: str = None
    description: str = None


@router.get("/", response_model=List[DomainResponse])
async def get_user_domains(user_id: str):
    """获取用户的所有领域"""
    domains = await user_service.get_user_domains(user_id)
    
    # 计算每个领域的文档数量
    enriched_domains = []
    for domain in domains:
        documents = await user_service.get_domain_documents(domain["id"])
        domain["document_count"] = len(documents)
        enriched_domains.append(domain)
    
    return enriched_domains

@router.post("/", response_model=DomainResponse)
async def create_domain(
    domain_data: DomainCreate,
    user_id: str
):
    """创建新领域"""
    if not domain_data.name.strip():
        raise HTTPException(status_code=400, detail="领域名称不能为空")
    
    domain = await user_service.create_domain(
        user_id=user_id,
        name=domain_data.name,
        description=domain_data.description
    )
    
    return {
        **domain.to_dict(),
        "document_count": 0
    }

@router.get("/active", response_model=Optional[DomainResponse])
async def get_active_domain(user_id: str):
    """获取用户的活跃领域"""
    domain = await user_service.get_active_domain(user_id)
    if not domain:
        return None
    
    documents = await user_service.get_domain_documents(domain["id"])
    return {
        **domain,
        "document_count": len(documents)
    }

@router.put("/{domain_id}/activate", response_model=Dict[str, bool])
async def set_active_domain(
    domain_id: str,
    user_id: str
):
    """设置活跃领域"""
    success = await user_service.set_active_domain(user_id, domain_id)
    if not success:
        raise HTTPException(status_code=404, detail="领域不存在或无权限")
    
    return {"success": success}

@router.put("/{domain_id}", response_model=DomainResponse)
async def update_domain(
    domain_id: str,
    domain_data: DomainUpdate,
    user_id: str
):
    """更新领域信息"""
    # 实现更新逻辑
    pass

@router.delete("/{domain_id}", response_model=Dict[str, bool])
async def delete_domain(
    domain_id: str,
    user_id: str
):
    """删除领域"""
    # 实现删除逻辑
    pass