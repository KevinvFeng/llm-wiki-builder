import openai
import os
from typing import AsyncGenerator, List, Dict, Optional
from datetime import datetime
import json
import asyncio
from enum import Enum

class ModelProvider(Enum):
    DEEPSEEK = "deepseek"
    KIMI = "kimi"
    QWEN = "qwen"
    OPENAI = "openai"

class ModelConfig:
    CONFIGS = {
        ModelProvider.DEEPSEEK: {
            "base_url": "https://api.deepseek.com/v1",
            "models": {
                "reasoner": "deepseek-reasoner",
                "chat": "deepseek-chat",
                "coder": "deepseek-coder"
            }
        },
        ModelProvider.KIMI: {
            "base_url": "https://api.moonshot.cn/v1",
            "models": {
                "reasoner": "kimi-latest",
                "chat": "kimi-8k",
                "long": "kimi-128k"
            }
        },
        ModelProvider.QWEN: {
            "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
            "models": {
                "reasoner": "qwen-turbo",
                "chat": "qwen-plus",
                "long": "qwen-max"
            }
        },
        ModelProvider.OPENAI: {
            "base_url": "https://api.openai.com/v1",
            "models": {
                "reasoner": "gpt-4",
                "chat": "gpt-3.5-turbo",
                "long": "gpt-4-turbo-preview"
            }
        }
    }

class MultiLLMService:
    def __init__(self):
        self.clients = {}
        self._initialize_clients()
    
    def _initialize_clients(self):
        """初始化所有模型的客户端"""
        for provider in ModelProvider:
            config = ModelConfig.CONFIGS[provider]
            api_key_env = f"{provider.value.upper()}_API_KEY"
            api_key = os.getenv(api_key_env)
            
            if api_key:
                self.clients[provider] = openai.AsyncOpenAI(
                    api_key=api_key,
                    base_url=config["base_url"]
                )
    
    def get_available_providers(self) -> List[Dict[str, str]]:
        """获取可用的模型提供商"""
        available = []
        for provider in ModelProvider:
            if provider in self.clients:
                config = ModelConfig.CONFIGS[provider]
                available.append({
                    "provider": provider.value,
                    "models": list(config["models"].values())
                })
        return available
    
    def get_client(self, provider: str, model_type: str = "reasoner") -> tuple:
        """获取指定提供商和模型的客户端"""
        try:
            provider_enum = ModelProvider(provider)
            if provider_enum not in self.clients:
                raise ValueError(f"Provider {provider} not configured")
            
            config = ModelConfig.CONFIGS[provider_enum]
            model_name = config["models"][model_type]
            
            return self.clients[provider_enum], model_name
        except KeyError as e:
            raise ValueError(f"Invalid model type: {model_type}")
    
    async def generate_content_stream(
        self, 
        topic: str, 
        description: str = "",
        parent_context: str = "",
        provider: str = "deepseek",
        model_type: str = "reasoner"
    ) -> AsyncGenerator[str, None]:
        """生成内容流"""
        client, model_name = self.get_client(provider, model_type)
        
        prompt = f"""
        请详细阐述关于"{topic}"的领域知识。
        
        {f'背景信息: {description}' if description else ''}
        {f'父文档上下文: {parent_context}' if parent_context else ''}
        
        要求：
        1. 使用清晰的Markdown格式
        2. 包含概述、核心概念、应用场景、相关技术等内容
        3. 如果涉及专业术语，请用**加粗**标记
        4. 适当使用列表、表格、代码块等格式
        5. 在内容末尾，列出3-5个可能需要进一步阐述的关键概念
        
        请开始生成内容：
        """
        
        try:
            stream = await client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": "你是一个专业的领域知识专家，擅长构建系统性的知识体系。"},
                    {"role": "user", "content": prompt}
                ],
                stream=True,
                temperature=0.7,
                max_tokens=4000
            )
            
            async for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    yield chunk.choices[0].delta.content
                    
        except Exception as e:
            yield f"生成内容时出错: {str(e)}"
    
    async def expand_keyword(
        self, 
        keyword: str, 
        parent_context: str,
        provider: str = "deepseek",
        model_type: str = "reasoner"
    ) -> AsyncGenerator[str, None]:
        """扩展关键词"""
        client, model_name = self.get_client(provider, model_type)
        
        prompt = f"""
        请详细阐述"{keyword}"这个概念。
        
        上下文信息：
        {parent_context}
        
        要求：
        1. 解释这个概念的精确含义
        2. 说明其在原知识体系中的作用和意义
        3. 提供相关的例子或应用场景
        4. 使用Markdown格式，结构清晰
        5. 如果有相关概念，请用链接形式标注
        
        请开始详细解释：
        """
        
        try:
            stream = await client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": "你是一个专业的知识解释专家，擅长深入浅出地解释复杂概念。"},
                    {"role": "user", "content": prompt}
                ],
                stream=True,
                temperature=0.7,
                max_tokens=3000
            )
            
            async for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    yield chunk.choices[0].delta.content
                    
        except Exception as e:
            yield f"扩展关键词时出错: {str(e)}"
    
    async def extract_keywords(
        self, 
        content: str,
        provider: str = "deepseek",
        model_type: str = "reasoner"
    ) -> List[str]:
        """提取关键词"""
        client, model_name = self.get_client(provider, model_type)
        
        prompt = f"""
        请从以下文本中提取3-5个最重要的关键概念，这些概念可能需要单独的文档来详细阐述。
        
        文本内容：
        {content}
        
        请以JSON格式返回，格式如下：
        {{
            "keywords": ["概念1", "概念2", "概念3"]
        }}
        """
        
        try:
            response = await client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": "你是一个专业的文本分析专家，擅长提取关键概念。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=200
            )
            
            result = response.choices[0].message.content
            keywords_data = json.loads(result)
            return keywords_data.get("keywords", [])
            
        except Exception as e:
            print(f"提取关键词时出错: {str(e)}")
            return []