"""
收藏服务
管理用户收藏的文档和答案
"""

import logging
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_

from src.models import Favorite, Document
from .base_service import BaseService


class FavoriteService(BaseService):
    """收藏服务类"""
    
    def __init__(self):
        super().__init__()
    
    def add_favorite(self, user_id: int, document_id: int, snippet: str = None,
                    note: str = None, category: str = 'default') -> Optional[Favorite]:
        """
        添加收藏
        
        Args:
            user_id: 用户ID
            document_id: 文档ID
            snippet: 内容片段
            note: 备注
            category: 分类
            
        Returns:
            收藏对象，已存在则返回None
        """
        try:
            with db_manager.get_session() as session:
                # 检查是否已收藏
                existing = session.query(Favorite).filter(
                    and_(
                        Favorite.user_id == user_id,
                        Favorite.document_id == document_id
                    )
                ).first()
                
                if existing:
                    self.log_info(f"文档 {document_id} 已被用户 {user_id} 收藏")
                    return None
                
                favorite = Favorite(
                    user_id=user_id,
                    document_id=document_id,
                    snippet=snippet,
                    note=note,
                    category=category
                )
                
                session.add(favorite)
                session.commit()
                session.refresh(favorite)
                
                self.log_info(f"添加收藏成功: 用户 {user_id} 收藏文档 {document_id}")
                return favorite
                
        except Exception as e:
            self.log_error(e, f"添加收藏失败: {e}")
            return None
    
    def remove_favorite(self, user_id: int, document_id: int) -> bool:
        """
        取消收藏
        
        Args:
            user_id: 用户ID
            document_id: 文档ID
            
        Returns:
            是否成功
        """
        try:
            with db_manager.get_session() as session:
                favorite = session.query(Favorite).filter(
                    and_(
                        Favorite.user_id == user_id,
                        Favorite.document_id == document_id
                    )
                ).first()
                
                if favorite:
                    session.delete(favorite)
                    session.commit()
                    self.log_info(f"取消收藏成功: 用户 {user_id} 取消收藏文档 {document_id}")
                    return True
                
                return False
                
        except Exception as e:
            self.log_error(e, f"取消收藏失败: {e}")
            return False
    
    def get_user_favorites(self, user_id: int, category: str = None) -> List[Favorite]:
        """
        获取用户收藏列表
        
        Args:
            user_id: 用户ID
            category: 分类筛选
            
        Returns:
            收藏列表
        """
        try:
            with db_manager.get_session() as session:
                query = session.query(Favorite).filter(Favorite.user_id == user_id)
                
                if category:
                    query = query.filter(Favorite.category == category)
                
                return query.order_by(Favorite.created_at.desc()).all()
                
        except Exception as e:
            self.log_error(e, f"获取用户 {user_id} 收藏列表失败")
            return []
    
    def is_favorited(self, user_id: int, document_id: int) -> bool:
        """检查是否已收藏"""
        try:
            with db_manager.get_session() as session:
                favorite = session.query(Favorite).filter(
                    and_(
                        Favorite.user_id == user_id,
                        Favorite.document_id == document_id
                    )
                ).first()
                return favorite is not None
        except Exception as e:
            self.log_error(e, "检查收藏状态失败")
            return False