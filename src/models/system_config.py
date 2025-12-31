"""
系统配置模型
"""

from sqlalchemy import Column, Integer, String, Text
from .base import Base, TimestampMixin


class SystemConfig(Base, TimestampMixin):
    """系统配置表模型"""
    
    __tablename__ = 'system_config'
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment='配置ID')
    config_key = Column(String(100), unique=True, nullable=False, index=True, comment='配置键')
    config_value = Column(Text, nullable=True, comment='配置值')
    description = Column(Text, nullable=True, comment='配置描述')
    
    def __repr__(self):
        return f"<SystemConfig(key='{self.config_key}', value='{self.config_value}')>"
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'config_key': self.config_key,
            'config_value': self.config_value,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }