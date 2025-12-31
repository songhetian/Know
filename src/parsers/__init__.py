"""
文档解析包
支持多种文档格式的文本提取
"""

from .base_parser import BaseParser
from .parser_factory import ParserFactory
from .pdf_parser import PDFParser
from .docx_parser import DocxParser
from .txt_parser import TxtParser
from .pptx_parser import PptxParser
from .xlsx_parser import XlsxParser

__all__ = [
    'BaseParser',
    'ParserFactory',
    'PDFParser',
    'DocxParser',
    'TxtParser',
    'PptxParser',
    'XlsxParser'
]