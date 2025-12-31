"""
评分服务
管理文档评分
"""

import logging
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import and_, func

from src.models import DocumentRating, Document
from .base_service import BaseService


class RatingService(BaseService):
    """评分服务类"""
    
    def __init__(self):
        super().__init__()
    
    def rate_document(self, user_id: int, document_id: int, rating: int,
                     comment: str = None) -> Optional[DocumentRating]:
        """
        对文档评分
        
        Args:
            user_id: 用户ID
            document_id: 文档ID
            rating: 评分(1-5)
            comment: 评论
            
        Returns:
            评分对象
        """
        try:
            with db_manager.get_session() as session:
                # 检查是否已评分
                existing = session.query(DocumentRating).filter(
                    and_(
                        DocumentRating.user_id == user_id,
                        DocumentRating.document_id == document_id
                    )
                ).first()
                
                if existing:
                    # 更新评分
                    existing.rating = rating
                    existing.comment = comment
                    session.commit()
                    self.log_info(f"更新评分成功: 用户 {user_id} 对文档 {document_id} 评分 {rating}")
                    return existing
                else:
                    # 新建评分
                    rating_obj = DocumentRating(
                        user_id=user_id,
                        document_id=document_id,
                        rating=rating,
                        comment=comment
                    )
                    
                    session.add(rating_obj)
                    session.commit()
                    session.refresh(rating_obj)
                    
                    self.log_info(f"评分成功: 用户 {user_id} 对文档 {document_id} 评分 {rating}")
                    return rating_obj
                    
        except Exception as e:
            self.log_error(e, f"评分失败: {e}")
            return None
    
    def get_document_ratings(self, document_id: int) -> List[DocumentRating]:
        """
        获取文档的所有评分
        
        Args:
            document_id: 文档ID
            
        Returns:
            评分列表
        """
        try:
            with db_manager.get_session() as session:
                return session.query(DocumentRating).filter(
                    DocumentRating.document_id == document_id
                ).order_by(DocumentRating.created_at.desc()).all()
        except Exception as e:
            self.log_error(e, f"获取文档 {document_id} 评分失败")
            return []
    
    def get_average_rating(self, document_id: int) -> float:
        """
        获取文档平均评分
        
        Args:
            document_id: 文档ID
            
        Returns:
            平均评分，无评分返回0
        """
        try:
            with db_manager.get_session() as session:
                result = session.query(
                    func.avg(DocumentRating.rating)
                ).filter(
                    DocumentRating.document_id == document_id
                ).scalar()
                
                return round(result, 1) if result else 0.0
                
        except Exception as e:
            self.log_error(e, f"获取文档 {document_id} 平均评分失败")
            return 0.0
    
    def get_user_rating(self, user_id: int, document_id: int) -> Optional[int]:
        """
        获取用户对文档的评分
        
        Args:
            user_id: 用户ID
            document_id: 文档ID
            
        Returns:
            评分，未评分返回None
        """
        try:
            with db_manager.get_session() as session:
                rating = session.query(DocumentRating).filter(
                    and_(
                        DocumentRating.user_id == user_id,
                        DocumentRating.document_id == document_id
                    )
                ).first()
                
                return rating.rating if rating else None
                
        except Exception as e:
            self.log_error(e, "获取用户评分失败")
            return None
    
    def get_top_rated_documents(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        获取评分最高的文档
        
        Args:
            limit: 返回数量限制
            
        Returns:
            文档列表（含评分信息）
        """
        try:
            with db_manager.get_session() as session:
                results = session.query(
                    Document.id,
                    Document.title,
                    Document.filename,
                    Document.download_count,
                    func.avg(DocumentRating.rating).label('avg_rating'),
                    func.count(DocumentRating.id).label('rating_count')
                ).join(
                    DocumentRating, Document.id == DocumentRating.document_id
                ).group_by(
                    Document.id
                ).order_by(
                    func.avg(DocumentRating.rating).desc()
                ).limit(limit).all()
                
                return [
                    {
                        'id': r[0],
                        'title': r[1],
                        'filename': r[2],
                        'download_count': r[3],
                        'avg_rating': round(r[4], 1),
                        'rating_count': r[5]
                    }
                    for r in results
                ]
                
        except Exception as e:
            self.log_error(e, "获取热门文档失败")
            return []