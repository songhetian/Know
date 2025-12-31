"""
DOCX文档解析器
使用python-docx库解析Word文档
"""

import logging
from typing import Dict, Any
from .base_parser import BaseParser


class DocxParser(BaseParser):
    """DOCX文档解析器"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['docx', 'doc']
        self.logger = logging.getLogger(__name__)
    
    def is_supported(self, file_path: str) -> bool:
        """检查文件是否支持"""
        return self.get_file_extension(file_path) in self.supported_extensions
    
    def parse(self, file_path: str) -> Dict[str, Any]:
        """
        解析DOCX文件
        
        Args:
            file_path: DOCX文件路径
            
        Returns:
            解析结果字典
        """
        if not self.validate_file(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        # 检查是否是旧版doc格式
        if file_path.lower().endswith('.doc'):
            self.logger.warning("旧版.doc格式需要转换为.docx，建议使用pypandoc进行转换")
            return {
                'content': '',
                'text': '',
                'metadata': {'error': '不支持旧版.doc格式，请转换为.docx'}
            }
        
        try:
            from docx import Document
            
            doc = Document(file_path)
            
            # 提取段落内容
            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text)
            
            # 提取表格内容
            tables = []
            for table in doc.tables:
                table_text = []
                for row in table.rows:
                    row_text = [cell.text.strip() for cell in row.cells]
                    table_text.append(' | '.join(row_text))
                if table_text:
                    tables.append('\n'.join(table_text))
            
            # 提取元数据
            core_props = doc.core_properties
            metadata = {
                'title': core_props.title or '',
                'author': core_props.author or '',
                'subject': core_props.subject or '',
                'created': str(core_props.created) if core_props.created else '',
                'modified': str(core_props.modified) if core_props.modified else '',
                'paragraph_count': len(paragraphs),
                'table_count': len(tables)
            }
            
            content = '\n\n'.join(paragraphs)
            if tables:
                content += '\n\n--- 表格内容 ---\n\n' + '\n\n'.join(tables)
            
            return {
                'content': content,
                'text': content,
                'metadata': metadata
            }
            
        except ImportError:
            self.logger.error("python-docx库未安装，请运行: pip install python-docx")
            raise ImportError("需要安装python-docx库")
        except Exception as e:
            self.logger.error(f"解析DOCX文件失败: {e}")
            raise
