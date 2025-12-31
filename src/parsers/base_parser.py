"""
文档解析器基类
定义所有解析器的公共接口
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from pathlib import Path


class BaseParser(ABC):
    """文档解析器基类"""
    
    def __init__(self):
        self.supported_extensions = []
    
    @abstractmethod
    def parse(self, file_path: str) -> Dict[str, Any]:
        """
        解析文档内容
        
        Args:
            file_path: 文件路径
            
        Returns:
            包含解析结果的字典:
            {
                'content': str,  # 原始内容
                'text': str,     # 纯文本内容
                'metadata': dict  # 元数据
            }
        """
        pass
    
    @abstractmethod
    def is_supported(self, file_path: str) -> bool:
        """检查文件是否支持"""
        pass
    
    def get_file_extension(self, file_path: str) -> str:
        """获取文件扩展名"""
        return Path(file_path).suffix.lower().lstrip('.')
    
    def validate_file(self, file_path: str) -> bool:
        """验证文件是否存在"""
        return Path(file_path).exists() and Path(file_path).is_file()