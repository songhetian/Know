"""
缓存工具类
提供简单的内存缓存功能
"""

import time
import hashlib
from typing import Any, Optional, Dict
from threading import Lock


class CacheUtils:
    """缓存工具类"""
    
    def __init__(self, default_ttl: int = 300):
        """
        初始化缓存工具
        
        Args:
            default_ttl: 默认缓存过期时间（秒）
        """
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.default_ttl = default_ttl
        self.lock = Lock()
    
    def generate_key(self, *args, **kwargs) -> str:
        """
        生成缓存键
        
        Args:
            *args: 位置参数
            **kwargs: 关键字参数
            
        Returns:
            缓存键（MD5哈希）
        """
        key_str = str(args) + str(sorted(kwargs.items()))
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def set(self, key: str, value: Any, ttl: int = None) -> None:
        """
        设置缓存
        
        Args:
            key: 缓存键
            value: 缓存值
            ttl: 过期时间（秒），None表示使用默认值
        """
        with self.lock:
            self.cache[key] = {
                'value': value,
                'expire_time': time.time() + (ttl or self.default_ttl)
            }
    
    def get(self, key: str) -> Optional[Any]:
        """
        获取缓存
        
        Args:
            key: 缓存键
            
        Returns:
            缓存值，如果不存在或已过期则返回None
        """
        with self.lock:
            if key not in self.cache:
                return None
            
            item = self.cache[key]
            
            # 检查是否过期
            if time.time() > item['expire_time']:
                del self.cache[key]
                return None
            
            return item['value']
    
    def delete(self, key: str) -> bool:
        """
        删除缓存
        
        Args:
            key: 缓存键
            
        Returns:
            是否删除成功
        """
        with self.lock:
            if key in self.cache:
                del self.cache[key]
                return True
            return False
    
    def clear(self) -> None:
        """清空所有缓存"""
        with self.lock:
            self.cache.clear()
    
    def cleanup_expired(self) -> int:
        """
        清理过期的缓存
        
        Returns:
            清理的缓存项数量
        """
        with self.lock:
            current_time = time.time()
            expired_keys = [
                key for key, item in self.cache.items()
                if current_time > item['expire_time']
            ]
            
            for key in expired_keys:
                del self.cache[key]
            
            return len(expired_keys)
    
    def get_size(self) -> int:
        """获取缓存项数量"""
        with self.lock:
            return len(self.cache)
    
    def exists(self, key: str) -> bool:
        """
        检查缓存是否存在且未过期
        
        Args:
            key: 缓存键
            
        Returns:
            是否存在
        """
        return self.get(key) is not None


# 全局缓存实例
search_cache = CacheUtils(default_ttl=300)  # 搜索结果缓存5分钟
document_cache = CacheUtils(default_ttl=600)  # 文档缓存10分钟