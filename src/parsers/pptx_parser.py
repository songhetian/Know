"""
PPTX文档解析器
使用python-pptx库解析PowerPoint演示文稿
"""

import logging
from typing import Dict, Any
from .base_parser import BaseParser


class PptxParser(BaseParser):
    """PPTX文档解析器"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['pptx', 'ppt']
        self.logger = logging.getLogger(__name__)
    
    def is_supported(self, file_path: str) -> bool:
        """检查文件是否支持"""
        return self.get_file_extension(file_path) in self.supported_extensions
    
    def parse(self, file_path: str) -> Dict[str, Any]:
        """
        解析PPTX文件
        
        Args:
            file_path: PPTX文件路径
            
        Returns:
            解析结果字典
        """
        if not self.validate_file(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        # 检查是否是旧版ppt格式
        if file_path.lower().endswith('.ppt'):
            self.logger.warning("旧版.ppt格式需要转换为.pptx，建议使用pypandoc进行转换")
            return {
                'content': '',
                'text': '',
                'metadata': {'error': '不支持旧版.ppt格式，请转换为.pptx'}
            }
        
        try:
            from pptx import Presentation
            
            prs = Presentation(file_path)
            
            content_parts = []
            text_parts = []
            
            # 提取每张幻灯片的内容
            for slide_num, slide in enumerate(prs.slides, 1):
                slide_content = []
                
                # 提取文本框内容
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        slide_content.append(shape.text)
                
                # 提取表格内容
                for shape in slide.shapes:
                    if shape.has_table:
                        table = shape.table
                        for row in table.rows:
                            row_text = [cell.text.strip() for cell in row.cells]
                            slide_content.append(' | '.join(row_text))
                
                if slide_content:
                    content_parts.append(f"--- 幻灯片 {slide_num} ---\n" + '\n'.join(slide_content))
                    text_parts.append('\n'.join(slide_content))
            
            # 提取元数据
            metadata = {
                'slide_count': len(prs.slides),
                'slide_width': prs.slide_width,
                'slide_height': prs.slide_height
            }
            
            content = '\n\n'.join(content_parts)
            text = '\n\n'.join(text_parts)
            
            return {
                'content': content,
                'text': text,
                'metadata': metadata
            }
            
        except ImportError:
            self.logger.error("python-pptx库未安装，请运行: pip install python-pptx")
            raise ImportError("需要安装python-pptx库")
        except Exception as e:
            self.logger.error(f"解析PPTX文件失败: {e}")
            raise