import httpx
import json
import os
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import uuid

class WeChatService:
    def __init__(self):
        self.appid = os.getenv("WECHAT_APPID")
        self.secret = os.getenv("WECHAT_SECRET")
        self.base_url = "https://api.weixin.qq.com"
    
    async def get_access_token(self) -> str:
        """获取微信access_token"""
        url = f"{self.base_url}/cgi-bin/token"
        params = {
            "grant_type": "client_credential",
            "appid": self.appid,
            "secret": self.secret
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            data = response.json()
            
            if "access_token" in data:
                return data["access_token"]
            else:
                raise Exception(f"Failed to get access token: {data}")
    
    async def get_qr_code(self, scene: str = None) -> Dict[str, Any]:
        """获取登录二维码"""
        if not scene:
            scene = str(uuid.uuid4())
            
        access_token = await self.get_access_token()
        url = f"{self.base_url}/cgi-bin/qrcode/create"
        params = {"access_token": access_token}
        
        data = {
            "expire_seconds": 600,  # 10分钟过期
            "action_name": "QR_SCENE",
            "action_info": {
                "scene": {"scene_str": scene}
            }
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(url, params=params, json=data)
            result = response.json()
            
            return {
                "ticket": result.get("ticket"),
                "url": result.get("url"),
                "scene": scene
            }
    
    async def get_user_info(self, openid: str) -> Dict[str, Any]:
        """获取用户信息"""
        access_token = await self.get_access_token()
        url = f"{self.base_url}/cgi-bin/user/info"
        params = {
            "access_token": access_token,
            "openid": openid,
            "lang": "zh_CN"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            return response.json()
    
    async def check_login_status(self, scene: str) -> Optional[Dict[str, Any]]:
        """检查扫码登录状态（模拟，实际应该使用数据库或缓存）"""
        # 这里应该实现实际的扫码状态检查逻辑
        # 暂时返回模拟数据
        return None

class MockWeChatService:
    """模拟微信登录服务，用于开发环境"""
    
    async def get_qr_code(self, scene: str = None) -> Dict[str, Any]:
        """模拟获取二维码"""
        if not scene:
            scene = str(uuid.uuid4())
            
        return {
            "ticket": f"mock_ticket_{scene}",
            "url": f"https://mock.weixin.qq.com/qrcode/{scene}",
            "scene": scene
        }
    
    async def check_login_status(self, scene: str) -> Optional[Dict[str, Any]]:
        """模拟检查登录状态"""
        # 模拟3秒后登录成功
        import asyncio
        await asyncio.sleep(3)
        
        return {
            "openid": f"mock_openid_{scene}",
            "nickname": f"用户{scene[:8]}",
            "headimgurl": "https://via.placeholder.com/132x132"
        }