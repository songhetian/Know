"""
PDF文档解析器
使用pdfplumber库解析PDF文件
"""

import logging
from typing import Dict, Any
from .base_parser import BaseParser


class PDFParser(BaseParser):
    """PDF文档解析器"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['pdf']
        self.logger = logging.getLogger(__name__)
    
    def is_supported(self, file_path: str) -> bool:
        """检查文件是否支持"""
        return self.get_file_extension(file_path) in self.supported_extensions
    
    def parse(self, file_path: str) -> Dict[str, Any]:
        """
        解析PDF文件
        
        Args:
            file_path: PDF文件路径
            
        Returns:
            解析结果字典
        """
        if not self.validate_file(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        try:
            import pdfplumber
            
            content_parts = []
            text_parts = []
            
            with pdfplumber.open(file_path) as pdf:
                # 提取元数据
                metadata = {
                    'page_count': len(pdf.pages),
                    'title': pdf.metadata.get('Title', ''),
                    'author': pdf.metadata.get('Author', ''),
                    'subject': pdf.metadata.get('Subject', ''),
                    'creator': pdf.metadata.get('Creator', ''),
                    'producer': pdf.metadata.get('Producer', '')
                }
                
                # 提取每页内容
                for page_num, page in enumerate(pdf.pages, 1):
                    text = page.extract_text()
                    if text:
                        content_parts.append(f"--- 第 {page_num} 页 ---\n{text}")
                        text_parts.append(text)
            
            content = '\n\n'.join(content_parts)
            text = '\n\n'.join(text_parts)
            
            return {
                'content': content,
                'text': text,
                'metadata': metadata
            }
            
        except ImportError:
            self.logger.error("pdfplumber库未安装，请运行: pip install pdfplumber")
            raise ImportError("需要安装pdfplumber库")
        except Exception as e:
            self.logger.error(f"解析PDF文件失败: {e}")
            raise
