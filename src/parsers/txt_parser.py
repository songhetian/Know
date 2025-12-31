"""
TXT文本解析器
解析纯文本文件
"""

import logging
import chardet
from typing import Dict, Any
from .base_parser import BaseParser


class TxtParser(BaseParser):
    """TXT文本解析器"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['txt', 'log', 'md', 'csv', 'json', 'xml', 'html', 'htm']
        self.logger = logging.getLogger(__name__)
    
    def is_supported(self, file_path: str) -> bool:
        """检查文件是否支持"""
        return self.get_file_extension(file_path) in self.supported_extensions
    
    def parse(self, file_path: str) -> Dict[str, Any]:
        """
        解析TXT文件
        
        Args:
            file_path: TXT文件路径
            
        Returns:
            解析结果字典
        """
        if not self.validate_file(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        try:
            # 检测文件编码
            with open(file_path, 'rb') as f:
                raw_data = f.read()
                encoding_result = chardet.detect(raw_data)
                encoding = encoding_result['encoding'] or 'utf-8'
                confidence = encoding_result['confidence']
            
            # 如果检测置信度较低，尝试常见编码
            if confidence < 0.7:
                for fallback_encoding in ['utf-8', 'gbk', 'gb2312', 'utf-16']:
                    try:
                        content = raw_data.decode(fallback_encoding)
                        encoding = fallback_encoding
                        break
                    except UnicodeDecodeError:
                        continue
            
            # 读取文件内容
            content = raw_data.decode(encoding, errors='replace')
            
            # 获取文件统计信息
            from pathlib import Path
            file_stat = Path(file_path).stat()
            
            metadata = {
                'encoding': encoding,
                'line_count': len(content.splitlines()),
                'char_count': len(content),
                'file_size': file_stat.st_size
            }
            
            return {
                'content': content,
                'text': content,
                'metadata': metadata
            }
            
        except Exception as e:
            self.logger.error(f"解析TXT文件失败: {e}")
            raise