"""
快捷回复服务
管理客服常用回复模板
"""

import logging
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from src.models import QuickReply, User
from .base_service import BaseService


class QuickReplyService(BaseService):
    """快捷回复服务类"""
    
    def __init__(self):
        super().__init__()
    
    def create_quick_reply(self, title: str, content: str, category: str = 'default',
                          user_id: int = None, is_public: bool = False) -> Optional[QuickReply]:
        """
        创建快捷回复
        
        Args:
            title: 回复标题
            content: 回复内容
            category: 分类
            user_id: 创建者ID
            is_public: 是否公开
            
        Returns:
            创建的快捷回复对象，失败返回None
        """
        try:
            with db_manager.get_session() as session:
                reply = QuickReply(
                    title=title,
                    content=content,
                    category=category,
                    user_id=user_id,
                    is_public=is_public,
                    usage_count=0,
                    sort_order=0
                )
                
                session.add(reply)
                session.commit()
                session.refresh(reply)
                
                self.log_info(f"创建快捷回复成功: {title}")
                return reply
                
        except Exception as e:
            self.log_error(e, f"创建快捷回复失败: {title}")
            return None
    
    def update_quick_reply(self, reply_id: int, **kwargs) -> bool:
        """
        更新快捷回复
        
        Args:
            reply_id: 回复ID
            **kwargs: 要更新的字段
            
        Returns:
            是否更新成功
        """
        try:
            with db_manager.get_session() as session:
                reply = session.query(QuickReply).filter(
                    QuickReply.id == reply_id
                ).first()
                
                if not reply:
                    self.log_warning(f"快捷回复ID {reply_id} 不存在")
                    return False
                
                # 更新字段
                for key, value in kwargs.items():
                    if hasattr(reply, key) and value is not None:
                        setattr(reply, key, value)
                
                session.commit()
                self.log_info(f"更新快捷回复成功: {reply_id}")
                return True
                
        except Exception as e:
            self.log_error(e, f"更新快捷回复失败: {reply_id}")
            return False
    
    def delete_quick_reply(self, reply_id: int) -> bool:
        """
        删除快捷回复
        
        Args:
            reply_id: 回复ID
            
        Returns:
            是否删除成功
        """
        try:
            with db_manager.get_session() as session:
                reply = session.query(QuickReply).filter(
                    QuickReply.id == reply_id
                ).first()
                
                if not reply:
                    self.log_warning(f"快捷回复ID {reply_id} 不存在")
                    return False
                
                session.delete(reply)
                session.commit()
                
                self.log_info(f"删除快捷回复成功: {reply_id}")
                return True
                
        except Exception as e:
            self.log_error(e, f"删除快捷回复失败: {reply_id}")
            return False
    
    def get_all_replies(self, user_id: int = None, category: str = None) -> List[QuickReply]:
        """
        获取快捷回复列表
        
        Args:
            user_id: 用户ID，None表示获取所有
            category: 分类筛选
            
        Returns:
            快捷回复列表
        """
        try:
            with db_manager.get_session() as session:
                query = session.query(QuickReply)
                
                # 筛选用户
                if user_id:
                    query = query.filter(
                        or_(
                            QuickReply.user_id == user_id,
                            QuickReply.is_public == True
                        )
                    )
                
                # 筛选分类
                if category:
                    query = query.filter(QuickReply.category == category)
                
                # 按使用次数和排序排序
                return query.order_by(
                    QuickReply.sort_order.asc(),
                    QuickReply.usage_count.desc()
                ).all()
                
        except Exception as e:
            self.log_error(e, "获取快捷回复列表失败")
            return []
    
    def increment_usage(self, reply_id: int) -> bool:
        """
        增加使用次数
        
        Args:
            reply_id: 回复ID
            
        Returns:
            是否成功
        """
        try:
            with db_manager.get_session() as session:
                reply = session.query(QuickReply).filter(
                    QuickReply.id == reply_id
                ).first()
                
                if reply:
                    reply.usage_count += 1
                    session.commit()
                    return True
                
                return False
                
        except Exception as e:
            self.log_error(e, f"增加使用次数失败: {reply_id}")
            return False
    
    def get_categories(self) -> List[str]:
        """获取所有分类"""
        try:
            with db_manager.get_session() as session:
                categories = session.query(QuickReply.category).distinct().all()
                return [c[0] for c in categories if c[0]]
        except Exception as e:
            self.log_error(e, "获取分类失败")
            return ['default']