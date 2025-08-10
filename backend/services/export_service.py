import os
import zipfile
from datetime import datetime
from typing import List, Dict
import json
import markdown
from jinja2 import Template
import asyncio

from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.future import select

from models.document import Document

class ExportService:
    def __init__(self):
        self.database_url = "sqlite+aiosqlite:///./knowledge.db"
        self.engine = create_async_engine(self.database_url)
        self.async_session = sessionmaker(
            self.engine, class_=AsyncSession, expire_on_commit=False
        )
        self.export_dir = "exports"
        os.makedirs(self.export_dir, exist_ok=True)
    
    async def export_to_obsidian(self) -> str:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_filename = f"knowledge_export_{timestamp}.zip"
        zip_path = os.path.join(self.export_dir, zip_filename)
        
        try:
            os.makedirs(self.export_dir, exist_ok=True)
            
            async with self.async_session() as session:
                result = await session.execute(select(Document))
                documents = result.scalars().all()
                
                if not documents:
                    raise ValueError("没有找到可导出的文档")
                
                with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                    # 创建根目录
                    root_dir = f"knowledge_{timestamp}"
                    
                    # 创建索引文件
                    index_content = self._generate_index(documents)
                    zipf.writestr(f"{root_dir}/00_索引.md", index_content)
                    
                    # 创建所有文档文件
                    doc_files = await self._create_document_files(documents)
                    for filename, content in doc_files.items():
                        zipf.writestr(f"{root_dir}/{filename}", content)
                    
                    # 创建知识图谱可视化
                    graph_content = self._generate_knowledge_graph(documents)
                    zipf.writestr(f"{root_dir}/知识图谱.md", graph_content)
                    
                    # 创建元数据文件
                    metadata = {
                        "export_time": timestamp,
                        "total_documents": len(documents),
                        "version": "1.0"
                    }
                    zipf.writestr(f"{root_dir}/metadata.json", json.dumps(metadata, indent=2, ensure_ascii=False))
            
            print(f"导出成功: {zip_path}")
            return zip_filename
            
        except Exception as e:
            print(f"导出错误: {str(e)}")
            raise e
    
    def _generate_index(self, documents: List[Document]) -> str:
        index_content = f"""# 领域知识体系索引

*导出时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}*
*总文档数: {len(documents)}*

## 目录结构

"""
        
        # 构建树形结构
        doc_dict = {doc.id: doc for doc in documents}
        root_docs = [doc for doc in documents if doc.parent_id is None]
        
        def build_tree_structure(docs, level=0):
            content = ""
            for doc in docs:
                indent = "  " * level
                content += f"{indent}- [[{doc.title}]]\n"
                
                children = [d for d in documents if d.parent_id == doc.id]
                if children:
                    content += build_tree_structure(children, level + 1)
            return content
        
        index_content += build_tree_structure(root_docs)
        
        index_content += f"""
## 所有文档列表

"""
        
        for doc in documents:
            index_content += f"- [[{doc.title}]] - {doc.description}\n"
        
        return index_content
    
    async def _create_document_files(self, documents: List[Document]) -> Dict[str, str]:
        files = {}
        
        for doc in documents:
            filename = f"{doc.title}.md"
            # 清理文件名中的特殊字符
            filename = "".join(c for c in filename if c.isalnum() or c in (' ', '-', '_', '.')).rstrip()
            
            # 构建内容
            content = f"""# {doc.title}

*创建时间: {doc.created_at.strftime("%Y-%m-%d %H:%M:%S")}*
*最后更新: {doc.updated_at.strftime("%Y-%m-%d %H:%M:%S")}*

"""
            
            if doc.parent_id:
                parent_doc = next((d for d in documents if d.id == doc.parent_id), None)
                if parent_doc:
                    content += f"**父文档**: [[{parent_doc.title}]]\n\n"
            
            content += doc.content
            
            # 添加相关链接
            if doc.keywords:
                try:
                    keywords = json.loads(doc.keywords)
                    if keywords:
                        content += "\n\n## 相关概念\n\n"
                        for keyword in keywords:
                            # 检查是否存在同名文档
                            related_doc = next((d for d in documents if d.title == keyword), None)
                            if related_doc:
                                content += f"- [[{keyword}]]\n"
                            else:
                                content += f"- {keyword}\n"
                except json.JSONDecodeError:
                    pass
            
            # 添加子文档链接
            children = [d for d in documents if d.parent_id == doc.id]
            if children:
                content += "\n\n## 子主题\n\n"
                for child in children:
                    content += f"- [[{child.title}]]\n"
            
            files[filename] = content
        
        return files
    
    def _generate_knowledge_graph(self, documents: List[Document]) -> str:
        graph_content = """# 知识图谱可视化

```mermaid
graph TD
"""
        
        # 构建Mermaid图表
        for doc in documents:
            safe_title = doc.title.replace('"', '"')
            graph_content += f'    {doc.id}["{safe_title}"]\n'
            
            # 添加父子关系
            if doc.parent_id:
                graph_content += f'    {doc.parent_id} --> {doc.id}\n'
            
            # 添加关键词关系
            if doc.keywords:
                try:
                    keywords = json.loads(doc.keywords)
                    for keyword in keywords:
                        related_doc = next((d for d in documents if d.title == keyword), None)
                        if related_doc and related_doc.id != doc.id:
                            graph_content += f'    {doc.id} --- {related_doc.id}\n'
                except json.JSONDecodeError:
                    pass
        
        graph_content += """
```

## 图谱说明

这个知识图谱展示了你构建的领域知识体系：
- 箭头表示父子关系（从父文档指向子文档）
- 虚线表示相关概念之间的关联
- 每个节点代表一个知识主题

你可以使用Obsidian的Mermaid插件来查看这个图谱的交互式版本。
"""
        
        return graph_content