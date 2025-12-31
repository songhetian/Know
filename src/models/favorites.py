"""
收藏和评分模型
用于收藏文档和对文档评分
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from .base import BaseModel


class Favorite(BaseModel):
    """收藏模型"""
    
    __tablename__ = 'favorites'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, comment='用户ID')
    document_id = Column(Integer, ForeignKey('documents.id'), comment='文档ID')
    snippet = Column(Text, comment='收藏的内容片段')
    note = Column(Text, comment='收藏备注')
    category = Column(String(50), default='default', comment='分类')
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    
    # 关系
    user = relationship('User', back_populates='favorites')
    document = relationship('Document', back_populates='favorites')
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'document_id': self.document_id,
            'snippet': self.snippet,
            'note': self.note,
            'category': self.category,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class DocumentRating(BaseModel):
    """文档评分模型"""
    
    __tablename__ = 'document_ratings'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, comment='用户ID')
    document_id = Column(Integer, ForeignKey('documents.id'), nullable=False, comment='文档ID')
    rating = Column(Integer, nullable=False, comment='评分(1-5)')
    comment = Column(Text, comment='评论')
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    
    # 关系
    user = relationship('User', back_populates='ratings')
    document = relationship('Document', back_populates='ratings')
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'document_id': self.document_id,
            'rating': self.rating,
            'comment': self.comment,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }