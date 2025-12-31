"""
标签模型
"""

from sqlalchemy import Column, Integer, String, Text
from .base import Base, TimestampMixin


class Tag(Base, TimestampMixin):
    """标签表模型"""
    
    __tablename__ = 'tags'
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment='标签ID')
    name = Column(String(50), unique=True, nullable=False, index=True, comment='标签名称')
    color = Column(String(7), default='#007ACC', nullable=False, comment='标签颜色')
    description = Column(Text, nullable=True, comment='标签描述')
    
    def __repr__(self):
        return f"<Tag(id={self.id}, name='{self.name}', color='{self.color}')>"
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'name': self.name,
            'color': self.color,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }