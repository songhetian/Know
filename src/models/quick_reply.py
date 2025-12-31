"""
快捷回复模型
用于客服常用回复模板
"""

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from .base import BaseModel


class QuickReply(BaseModel):
    """快捷回复模型"""
    
    __tablename__ = 'quick_replies'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(100), nullable=False, comment='回复标题')
    content = Column(Text, nullable=False, comment='回复内容')
    category = Column(String(50), default='default', comment='分类')
    user_id = Column(Integer, ForeignKey('users.id'), comment='创建者ID')
    usage_count = Column(Integer, default=0, comment='使用次数')
    is_public = Column(Boolean, default=False, comment='是否公开')
    sort_order = Column(Integer, default=0, comment='排序')
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)
    
    # 关系
    user = relationship('User', back_populates='quick_replies')
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'category': self.category,
            'user_id': self.user_id,
            'usage_count': self.usage_count,
            'is_public': self.is_public,
            'sort_order': self.sort_order,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }