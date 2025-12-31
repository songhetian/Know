"""
文档解析器工厂类
根据文件类型创建对应的解析器
"""

from typing import Dict, Type, Optional
from .base_parser import BaseParser
from .pdf_parser import PDFParser
from .docx_parser import DocxParser
from .txt_parser import TxtParser
from .pptx_parser import PptxParser
from .xlsx_parser import XlsxParser


class ParserFactory:
    """文档解析器工厂"""
    
    # 解析器注册表
    _parsers: Dict[str, Type[BaseParser]] = {
        'pdf': PDFParser,
        'docx': DocxParser,
        'doc': DocxParser,  # 使用docx解析器
        'txt': TxtParser,
        'pptx': PptxParser,
        'ppt': PptxParser,  # 使用pptx解析器
        'xlsx': XlsxParser,
        'xls': XlsxParser    # 使用xlsx解析器
    }
    
    @classmethod
    def get_parser(cls, file_path: str) -> Optional[BaseParser]:
        """
        根据文件路径获取对应的解析器
        
        Args:
            file_path: 文件路径
            
        Returns:
            解析器实例，如果不支持则返回None
        """
        from pathlib import Path
        extension = Path(file_path).suffix.lower().lstrip('.')
        
        parser_class = cls._parsers.get(extension)
        if parser_class:
            return parser_class()
        
        return None
    
    @classmethod
    def is_supported(cls, file_path: str) -> bool:
        """检查文件类型是否支持"""
        from pathlib import Path
        extension = Path(file_path).suffix.lower().lstrip('.')
        return extension in cls._parsers
    
    @classmethod
    def get_supported_extensions(cls) -> list:
        """获取支持的文件扩展名列表"""
        return list(cls._parsers.keys())
    
    @classmethod
    def register_parser(cls, extension: str, parser_class: Type[BaseParser]):
        """注册新的解析器"""
        cls._parsers[extension.lower()] = parser_class