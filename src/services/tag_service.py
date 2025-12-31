"""
标签服务
处理标签相关的业务逻辑
"""

import logging
from typing import Optional, List

from src.models import Tag
from .base_service import BaseService


class TagService(BaseService):
    """标签服务类"""
    
    def __init__(self):
        super().__init__()
    
    def create_tag(self, name: str, color: str = '#007ACC', description: str = None) -> Optional[Tag]:
        """
        创建标签
        
        Args:
            name: 标签名称
            color: 标签颜色
            description: 标签描述
            
        Returns:
            创建的标签对象，失败返回None
        """
        try:
            with db_manager.get_session() as session:
                # 检查标签是否已存在
                existing = session.query(Tag).filter(Tag.name == name).first()
                if existing:
                    self.log_warning(f"标签 '{name}' 已存在")
                    return existing
                
                tag = Tag(
                    name=name,
                    color=color,
                    description=description
                )
                
                session.add(tag)
                session.commit()
                session.refresh(tag)
                
                self.log_info(f"标签 '{name}' 创建成功")
                return tag
                
        except Exception as e:
            self.log_error(e, f"创建标签 '{name}' 失败")
            return None
    
    def update_tag(self, tag_id: int, **kwargs) -> Optional[Tag]:
        """
        更新标签
        
        Args:
            tag_id: 标签ID
            **kwargs: 要更新的字段
            
        Returns:
            更新后的标签对象，失败返回None
        """
        try:
            with db_manager.get_session() as session:
                tag = session.query(Tag).filter(Tag.id == tag_id).first()
                if not tag:
                    self.log_warning(f"标签ID {tag_id} 不存在")
                    return None
                
                # 更新允许的字段
                allowed_fields = ['name', 'color', 'description']
                for key, value in kwargs.items():
                    if key in allowed_fields and value is not None:
                        setattr(tag, key, value)
                
                session.commit()
                session.refresh(tag)
                
                self.log_info(f"标签 '{tag.name}' 更新成功")
                return tag
                
        except Exception as e:
            self.log_error(e, f"更新标签 {tag_id} 失败")
            return None
    
    def delete_tag(self, tag_id: int) -> bool:
        """
        删除标签
        
        Args:
            tag_id: 标签ID
            
        Returns:
            是否删除成功
        """
        try:
            with db_manager.get_session() as session:
                tag = session.query(Tag).filter(Tag.id == tag_id).first()
                if not tag:
                    self.log_warning(f"标签ID {tag_id} 不存在")
                    return False
                
                session.delete(tag)
                session.commit()
                
                self.log_info(f"标签 '{tag.name}' 已删除")
                return True
                
        except Exception as e:
            self.log_error(e, f"删除标签 {tag_id} 失败")
            return False
    
    def get_tag_by_id(self, tag_id: int) -> Optional[Tag]:
        """根据ID获取标签"""
        with db_manager.get_session() as session:
            return session.query(Tag).filter(Tag.id == tag_id).first()
    
    def get_tag_by_name(self, name: str) -> Optional[Tag]:
        """根据名称获取标签"""
        with db_manager.get_session() as session:
            return session.query(Tag).filter(Tag.name == name).first()
    
    def get_all_tags(self) -> List[Tag]:
        """获取所有标签"""
        with db_manager.get_session() as session:
            return session.query(Tag).order_by(Tag.name).all()
    
    def get_tag_count(self) -> int:
        """获取标签总数"""
        with db_manager.get_session() as session:
            return session.query(Tag).count()