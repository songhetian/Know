"""
搜索历史模型
"""

from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Numeric
from sqlalchemy.orm import relationship
from sqlalchemy import func
from .base import Base, TimestampMixin


class SearchHistory(Base, TimestampMixin):
    """搜索历史表模型"""
    
    __tablename__ = 'search_history'
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment='历史ID')
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True, comment='用户ID')
    query_text = Column(String(500), nullable=False, index=True, comment='搜索查询')
    search_time = Column(DateTime, default=func.now(), nullable=False, index=True, comment='搜索时间')
    results_count = Column(Integer, default=0, nullable=False, comment='结果数量')
    execution_time = Column(Numeric(10, 3), nullable=True, comment='执行时间（毫秒）')
    filters_used = Column(Text, nullable=True, comment='使用的筛选条件（JSON格式）')
    
    # 关系
    user = relationship('User', foreign_keys=[user_id])
    
    def __repr__(self):
        return f"<SearchHistory(id={self.id}, query='{self.query_text}', user_id={self.user_id})>"
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'query_text': self.query_text,
            'search_time': self.search_time.isoformat() if self.search_time else None,
            'results_count': self.results_count,
            'execution_time': float(self.execution_time) if self.execution_time else None,
            'filters_used': self.filters_used,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }