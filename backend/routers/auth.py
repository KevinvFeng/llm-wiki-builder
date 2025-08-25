from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Dict, Any
import asyncio

from services.wechat_service import WeChatService, MockWeChatService
from services.user_service import UserService

router = APIRouter(prefix="/api/auth", tags=["auth"])

user_service = UserService()
wechat_service = MockWeChatService()  # 使用模拟服务，生产环境可切换为WeChatService()

class QRCodeResponse(BaseModel):
    ticket: str
    url: str
    scene: str

class LoginStatusResponse(BaseModel):
    status: str
    user: Dict[str, Any] = None

class UserInfo(BaseModel):
    id: str
    openid: str
    nickname: str
    avatar_url: str
    tokens: int

# 扫码登录会话存储
login_sessions = {}

@router.get("/qr-code", response_model=QRCodeResponse)
async def get_login_qr_code():
    """获取登录二维码"""
    try:
        qr_data = await wechat_service.get_qr_code()
        login_sessions[qr_data["scene"]] = {
            "status": "pending",
            "user": None,
            "created_at": "now"
        }
        return QRCodeResponse(**qr_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/login-status/{scene}", response_model=LoginStatusResponse)
async def check_login_status(scene: str):
    """检查扫码登录状态"""
    if scene not in login_sessions:
        raise HTTPException(status_code=404, detail="二维码已过期")
    
    session = login_sessions[scene]
    
    # 模拟扫码登录
    if session["status"] == "pending":
        # 检查是否已扫码
        user_info = await wechat_service.check_login_status(scene)
        if user_info:
            # 创建或更新用户
            user = await user_service.create_or_update_user(
                openid=user_info["openid"],
                nickname=user_info["nickname"],
                avatar_url=user_info["headimgurl"]
            )
            
            session["status"] = "success"
            session["user"] = {
                "id": user.id,
                "openid": user.openid,
                "nickname": user.nickname,
                "avatar_url": user.avatar_url,
                "tokens": user.tokens
            }
    
    return LoginStatusResponse(**session)

@router.post("/mock-login")
async def mock_login():
    """开发环境模拟登录"""
    mock_user = await user_service.create_or_update_user(
        openid="mock_openid_123",
        nickname="测试用户",
        avatar_url="https://via.placeholder.com/132x132"
    )
    
    return {
        "user": {
            "id": mock_user.id,
            "openid": mock_user.openid,
            "nickname": mock_user.nickname,
            "avatar_url": mock_user.avatar_url,
            "tokens": mock_user.tokens
        }
    }

@router.get("/user/{user_id}", response_model=UserInfo)
async def get_user_info(user_id: str):
    """获取用户信息"""
    user = await user_service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    return UserInfo(
        id=user.id,
        openid=user.openid,
        nickname=user.nickname,
        avatar_url=user.avatar_url,
        tokens=user.tokens
    )