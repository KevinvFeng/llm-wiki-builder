import openai
import os
from typing import AsyncGenerator, List, Dict
from datetime import datetime
import json
import asyncio

class LLMService:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        base_url = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
        
        self.client = openai.AsyncOpenAI(
            api_key=api_key,
            base_url=base_url
        )
        
    async def generate_content_stream(
        self, 
        topic: str, 
        description: str = "",
        parent_context: str = ""
    ) -> AsyncGenerator[str, None]:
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
            stream = await self.client.chat.completions.create(
                model="deepseek-reasoner",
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
        parent_context: str
    ) -> AsyncGenerator[str, None]:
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
            stream = await self.client.chat.completions.create(
                model="deepseek-reasoner",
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
    
    async def extract_keywords(self, content: str) -> List[str]:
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
            response = await self.client.chat.completions.create(
                model="deepseek-reasoner",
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