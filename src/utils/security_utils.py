"""
安全工具类
提供密码哈希、验证等安全相关功能
"""

import bcrypt
import secrets
import string
from typing import Optional


class SecurityUtils:
    """安全工具类"""
    
    # 密码哈希相关
    SALT_ROUNDS = 12
    
    @staticmethod
    def hash_password(password: str) -> str:
        """
        对密码进行哈希处理
        
        Args:
            password: 明文密码
            
        Returns:
            哈希后的密码
        """
        password_bytes = password.encode('utf-8')
        salt = bcrypt.gensalt(rounds=SecurityUtils.SALT_ROUNDS)
        hashed = bcrypt.hashpw(password_bytes, salt)
        return hashed.decode('utf-8')
    
    @staticmethod
    def verify_password(password: str, hashed_password: str) -> bool:
        """
        验证密码
        
        Args:
            password: 明文密码
            hashed_password: 哈希后的密码
            
        Returns:
            是否匹配
        """
        password_bytes = password.encode('utf-8')
        hashed_bytes = hashed_password.encode('utf-8')
        return bcrypt.checkpw(password_bytes, hashed_bytes)
    
    @staticmethod
    def generate_random_password(length: int = 12) -> str:
        """
        生成随机密码
        
        Args:
            length: 密码长度
            
        Returns:
            随机密码
        """
        alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
        password = ''.join(secrets.choice(alphabet) for _ in range(length))
        return password
    
    @staticmethod
    def generate_token(length: int = 32) -> str:
        """
        生成随机令牌
        
        Args:
            length: 令牌长度
            
        Returns:
            随机令牌（十六进制字符串）
        """
        return secrets.token_hex(length)
    
    @staticmethod
    def validate_password_strength(password: str, min_length: int = 6) -> tuple[bool, str]:
        """
        验证密码强度
        
        Args:
            password: 密码
            min_length: 最小长度
            
        Returns:
            (是否有效, 错误信息)
        """
        if len(password) < min_length:
            return False, f"密码长度至少需要{min_length}个字符"
        
        if not any(char.isdigit() for char in password):
            return False, "密码必须包含至少一个数字"
        
        if not any(char.isalpha() for char in password):
            return False, "密码必须包含至少一个字母"
        
        return True, ""
    
    @staticmethod
    def sanitize_input(text: str, max_length: int = 1000) -> str:
        """
        清理用户输入，防止XSS攻击
        
        Args:
            text: 输入文本
            max_length: 最大长度
            
        Returns:
            清理后的文本
        """
        # 截断到最大长度
        text = text[:max_length]
        
        # 转义危险字符
        dangerous_chars = {
            '<': '&lt;',
            '>': '&gt;',
            '&': '&amp;',
            '"': '&quot;',
            "'": '&#x27;'
        }
        
        for char, replacement in dangerous_chars.items():
            text = text.replace(char, replacement)
        
        return text.strip()