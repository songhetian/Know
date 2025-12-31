"""
文件工具类
提供文件操作相关的辅助功能
"""

import os
import hashlib
import shutil
from pathlib import Path
from typing import Optional, Tuple, List
from datetime import datetime


class FileUtils:
    """文件工具类"""
    
    @staticmethod
    def get_file_hash(file_path: str, algorithm: str = 'md5') -> str:
        """
        计算文件哈希值
        
        Args:
            file_path: 文件路径
            algorithm: 哈希算法 (md5, sha1, sha256)
            
        Returns:
            文件的哈希值（十六进制字符串）
        """
        hash_func = hashlib.new(algorithm)
        
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                hash_func.update(chunk)
        
        return hash_func.hexdigest()
    
    @staticmethod
    def get_file_size(file_path: str) -> int:
        """获取文件大小（字节）"""
        return os.path.getsize(file_path)
    
    @staticmethod
    def get_file_extension(file_path: str) -> str:
        """获取文件扩展名"""
        return Path(file_path).suffix.lower()
    
    @staticmethod
    def get_mime_type(file_path: str) -> str:
        """
        获取文件的MIME类型
        
        Args:
            file_path: 文件路径
            
        Returns:
            MIME类型字符串
        """
        extension = FileUtils.get_file_extension(file_path)
        
        mime_types = {
            '.pdf': 'application/pdf',
            '.doc': 'application/msword',
            '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            '.txt': 'text/plain',
            '.ppt': 'application/vnd.ms-powerpoint',
            '.pptx': 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
            '.xls': 'application/vnd.ms-excel',
            '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            '.md': 'text/markdown',
            '.json': 'application/json',
            '.xml': 'application/xml',
            '.html': 'text/html',
            '.htm': 'text/html',
            '.csv': 'text/csv'
        }
        
        return mime_types.get(extension, 'application/octet-stream')
    
    @staticmethod
    def ensure_directory(directory: str) -> None:
        """确保目录存在，不存在则创建"""
        Path(directory).mkdir(parents=True, exist_ok=True)
    
    @staticmethod
    def generate_unique_filename(directory: str, filename: str) -> str:
        """
        生成唯一的文件名（避免文件名冲突）
        
        Args:
            directory: 目标目录
            filename: 原始文件名
            
        Returns:
            唯一的文件名
        """
        path = Path(directory) / filename
        counter = 1
        
        while path.exists():
            name = Path(filename).stem
            ext = Path(filename).suffix
            path = Path(directory) / f"{name}_{counter}{ext}"
            counter += 1
        
        return path.name
    
    @staticmethod
    def copy_file(source: str, destination: str) -> None:
        """
        复制文件
        
        Args:
            source: 源文件路径
            destination: 目标文件路径
        """
        FileUtils.ensure_directory(str(Path(destination).parent))
        shutil.copy2(source, destination)
    
    @staticmethod
    def move_file(source: str, destination: str) -> None:
        """
        移动文件
        
        Args:
            source: 源文件路径
            destination: 目标文件路径
        """
        FileUtils.ensure_directory(str(Path(destination).parent))
        shutil.move(source, destination)
    
    @staticmethod
    def delete_file(file_path: str) -> bool:
        """
        删除文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            是否删除成功
        """
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            return False
        except Exception:
            return False
    
    @staticmethod
    def format_file_size(size_bytes: int) -> str:
        """
        格式化文件大小为人类可读格式
        
        Args:
            size_bytes: 文件大小（字节）
            
        Returns:
            格式化后的字符串
        """
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} PB"
    
    @staticmethod
    def is_valid_filename(filename: str) -> bool:
        """检查文件名是否有效"""
        invalid_chars = '<>:"/\\|?*'
        return not any(char in filename for char in invalid_chars)
    
    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """
        清理文件名，移除非法字符
        
        Args:
            filename: 原始文件名
            
        Returns:
            清理后的文件名
        """
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '_')
        return filename
    
    @staticmethod
    def get_files_by_extension(directory: str, extensions: List[str]) -> List[str]:
        """
        获取指定扩展名的所有文件
        
        Args:
            directory: 目录路径
            extensions: 扩展名列表（如 ['.pdf', '.docx']）
            
        Returns:
            文件路径列表
        """
        files = []
        extensions = [ext.lower() if ext.startswith('.') else f'.{ext.lower()}' 
                      for ext in extensions]
        
        for file_path in Path(directory).rglob('*'):
            if file_path.is_file() and file_path.suffix.lower() in extensions:
                files.append(str(file_path))
        
        return files
    
    @staticmethod
    def create_temp_file(content: str, suffix: str = '.tmp') -> str:
        """
        创建临时文件
        
        Args:
            content: 文件内容
            suffix: 文件后缀
            
        Returns:
            临时文件路径
        """
        import tempfile
        fd, path = tempfile.mkstemp(suffix=suffix, text=True)
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                f.write(content)
            return path
        except Exception:
            os.close(fd)
            raise