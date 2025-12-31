"""
文档服务
处理文档相关的业务逻辑
"""

import logging
import shutil
from typing import Optional, List, Dict, Any
from datetime import datetime
from pathlib import Path
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func

from src.models import Document, DocumentContent, DocumentTag, Tag
from src.parsers import ParserFactory
from src.utils.file_utils import FileUtils
from .base_service import BaseService


class DocumentService(BaseService):
    """文档服务类"""
    
    def __init__(self, storage_path: str = None):
        super().__init__()
        self.storage_path = storage_path or './uploads'
        FileUtils.ensure_directory(self.storage_path)
        self.department_service = None
        self.quick_reply_service = None
        self.favorite_service = None
    
    def set_department_service(self, department_service):
        """设置部门服务"""
        self.department_service = department_service
    
    def set_quick_reply_service(self, quick_reply_service):
        """设置快捷回复服务"""
        self.quick_reply_service = quick_reply_service
    
    def set_favorite_service(self, favorite_service):
        """设置收藏服务"""
        self.favorite_service = favorite_service
    
    def upload_document(self, file_path: str, title: str, user_id: int, 
                        description: str = None, tags: List[str] = None, 
                        department_id: int = None) -> Optional[Document]:
        """
        上传文档
        
        Args:
            file_path: 源文件路径
            title: 文档标题
            user_id: 上传者ID
            description: 文档描述
            tags: 标签列表
            department_id: 部门ID
            
        Returns:
            创建的文档对象，失败返回None
        """
        try:
            # 检查文件是否支持
            if not ParserFactory.is_supported(file_path):
                self.log_warning(f"不支持的文件类型: {file_path}")
                return None
            
            # 获取文件信息
            filename = Path(file_path).name
            file_size = FileUtils.get_file_size(file_path)
            file_type = FileUtils.get_file_extension(file_path)
            mime_type = FileUtils.get_mime_type(file_path)
            
            # 生成唯一文件名并复制到存储目录
            unique_filename = FileUtils.generate_unique_filename(self.storage_path, filename)
            dest_path = Path(self.storage_path) / unique_filename
            FileUtils.copy_file(file_path, str(dest_path))
            
            # 解析文档内容
            parser = ParserFactory.get_parser(file_path)
            parse_result = parser.parse(file_path)
            
            # 创建文档记录
            with db_manager.get_session() as session:
                document = Document(
                    title=title,
                    filename=unique_filename,
                    file_path=str(dest_path),
                    file_size=file_size,
                    file_type=file_type.lstrip('.'),
                    mime_type=mime_type,
                    description=description,
                    uploaded_by=user_id,
                    upload_time=datetime.now(),
                    is_deleted=False,
                    department_id=department_id,
                    is_public=(department_id is None)
                )
                
                session.add(document)
                session.flush()  # 获取document.id
                
                # 创建文档内容记录
                content = DocumentContent(
                    document_id=document.id,
                    content=parse_result['content'],
                    content_text=parse_result['text']
                )
                session.add(content)
                
                # 添加标签
                if tags:
                    for tag_name in tags:
                        tag = session.query(Tag).filter(Tag.name == tag_name).first()
                        if not tag:
                            tag = Tag(name=tag_name)
                            session.add(tag)
                            session.flush()
                        
                        # 检查是否已关联
                        existing = session.query(DocumentTag).filter(
                            and_(
                                DocumentTag.document_id == document.id,
                                DocumentTag.tag_id == tag.id
                            )
                        ).first()
                        
                        if not existing:
                            doc_tag = DocumentTag(document_id=document.id, tag_id=tag.id)
                            session.add(doc_tag)
                
                session.commit()
                session.refresh(document)
                
                self.log_info(f"文档 '{title}' 上传成功")
                return document
                
        except Exception as e:
            self.log_error(e, f"上传文档失败: {file_path}")
            return None
    
    def delete_document(self, document_id: int, user_id: int) -> bool:
        """
        删除文档（软删除）
        
        Args:
            document_id: 文档ID
            user_id: 操作者ID
            
        Returns:
            是否删除成功
        """
        try:
            with db_manager.get_session() as session:
                document = session.query(Document).filter(
                    and_(Document.id == document_id, Document.is_deleted == False)
                ).first()
                
                if not document:
                    self.log_warning(f"文档ID {document_id} 不存在或已删除")
                    return False
                
                # 检查权限（管理员可以删除所有文档，用户只能删除自己的文档）
                from src.services import UserService
                user_service = UserService()
                if not user_service.is_admin(user_id) and document.uploaded_by != user_id:
                    self.log_warning(f"用户 {user_id} 无权删除文档 {document_id}")
                    return False
                
                # 软删除
                document.is_deleted = True
                session.commit()
                
                self.log_info(f"文档 '{document.title}' 已删除")
                return True
                
        except Exception as e:
            self.log_error(e, f"删除文档 {document_id} 失败")
            return False
    
    def update_document(self, document_id: int, user_id: int, **kwargs) -> Optional[Document]:
        """
        更新文档信息
        
        Args:
            document_id: 文档ID
            user_id: 操作者ID
            **kwargs: 要更新的字段
            
        Returns:
            更新后的文档对象，失败返回None
        """
        try:
            with db_manager.get_session() as session:
                document = session.query(Document).filter(Document.id == document_id).first()
                if not document:
                    self.log_warning(f"文档ID {document_id} 不存在")
                    return None
                
                # 检查权限
                from src.services import UserService
                user_service = UserService()
                if not user_service.is_admin(user_id) and document.uploaded_by != user_id:
                    self.log_warning(f"用户 {user_id} 无权修改文档 {document_id}")
                    return None
                
                # 更新允许的字段
                allowed_fields = ['title', 'description']
                for key, value in kwargs.items():
                    if key in allowed_fields and value is not None:
                        setattr(document, key, value)
                
                session.commit()
                session.refresh(document)
                
                self.log_info(f"文档 '{document.title}' 信息更新成功")
                return document
                
        except Exception as e:
            self.log_error(e, f"更新文档 {document_id} 失败")
            return None
    
    def get_document_by_id(self, document_id: int) -> Optional[Document]:
        """根据ID获取文档"""
        with db_manager.get_session() as session:
            return session.query(Document).filter(
                and_(Document.id == document_id, Document.is_deleted == False)
            ).first()
    
    def get_documents(self, user_id: int = None, file_type: str = None, 
                      tag: str = None, limit: int = 100, offset: int = 0) -> List[Document]:
        """
        获取文档列表
        
        Args:
            user_id: 用户ID筛选（None表示全部）
            file_type: 文件类型筛选
            tag: 标签筛选
            limit: 返回数量限制
            offset: 偏移量
            
        Returns:
            文档列表
        """
        with db_manager.get_session() as session:
            query = session.query(Document).filter(Document.is_deleted == False)
            
            if user_id is not None:
                query = query.filter(Document.uploaded_by == user_id)
            
            if file_type is not None:
                query = query.filter(Document.file_type == file_type)
            
            if tag is not None:
                query = query.join(DocumentTag).join(Tag).filter(Tag.name == tag)
            
            return query.order_by(Document.upload_time.desc()).limit(limit).offset(offset).all()
    
    def get_document_count(self, user_id: int = None) -> int:
        """获取文档总数"""
        with db_manager.get_session() as session:
            query = session.query(Document).filter(Document.is_deleted == False)
            if user_id is not None:
                query = query.filter(Document.uploaded_by == user_id)
            return query.count()
    
    def add_tag_to_document(self, document_id: int, tag_name: str, user_id: int) -> bool:
        """为文档添加标签"""
        try:
            with db_manager.get_session() as session:
                document = session.query(Document).filter(Document.id == document_id).first()
                if not document:
                    return False
                
                # 检查权限
                from src.services import UserService
                user_service = UserService()
                if not user_service.is_admin(user_id) and document.uploaded_by != user_id:
                    return False
                
                # 获取或创建标签
                tag = session.query(Tag).filter(Tag.name == tag_name).first()
                if not tag:
                    tag = Tag(name=tag_name)
                    session.add(tag)
                    session.flush()
                
                # 检查是否已关联
                existing = session.query(DocumentTag).filter(
                    and_(
                        DocumentTag.document_id == document_id,
                        DocumentTag.tag_id == tag.id
                    )
                ).first()
                
                if existing:
                    return True
                
                # 创建关联
                doc_tag = DocumentTag(document_id=document_id, tag_id=tag.id)
                session.add(doc_tag)
                session.commit()
                
                return True
                
        except Exception as e:
            self.log_error(e, f"为文档 {document_id} 添加标签失败")
            return False
    
    def remove_tag_from_document(self, document_id: int, tag_name: str, user_id: int) -> bool:
        """从文档移除标签"""
        try:
            with db_manager.get_session() as session:
                document = session.query(Document).filter(Document.id == document_id).first()
                if not document:
                    return False
                
                # 检查权限
                from src.services import UserService
                user_service = UserService()
                if not user_service.is_admin(user_id) and document.uploaded_by != user_id:
                    return False
                
                # 查找关联
                tag = session.query(Tag).filter(Tag.name == tag_name).first()
                if not tag:
                    return False
                
                doc_tag = session.query(DocumentTag).filter(
                    and_(
                        DocumentTag.document_id == document_id,
                        DocumentTag.tag_id == tag.id
                    )
                ).first()
                
                if doc_tag:
                    session.delete(doc_tag)
                    session.commit()
                
                return True
                
        except Exception as e:
            self.log_error(e, f"从文档 {document_id} 移除标签失败")
            return False
    
    def get_document_content(self, document_id: int) -> Optional[DocumentContent]:
        """获取文档内容"""
        with db_manager.get_session() as session:
            return session.query(DocumentContent).filter(
                DocumentContent.document_id == document_id
            ).first()
    
    def increment_download_count(self, document_id: int) -> bool:
        """增加文档下载次数"""
        try:
            with db_manager.get_session() as session:
                document = session.query(Document).filter(Document.id == document_id).first()
                if document:
                    document.download_count += 1
                    session.commit()
                    return True
                return False
        except Exception as e:
            self.log_error(e, f"更新文档 {document_id} 下载次数失败")
            return False
    
    def get_all_uploaders(self) -> List[Dict[str, Any]]:
        """获取所有上传者列表"""
        try:
            with db_manager.get_session() as session:
                uploaders = session.query(
                    Document.uploaded_by,
                    func.count(Document.id).label('count')
                ).filter(
                    Document.is_deleted == False
                ).group_by(
                    Document.uploaded_by
                ).all()
                
                from src.models import User
                result = []
                for uploader_id, count in uploaders:
                    user = session.query(User).filter(User.id == uploader_id).first()
                    if user:
                        result.append({
                            'id': user.id,
                            'username': user.username,
                            'document_count': count
                        })
                return result
                
        except Exception as e:
            self.log_error(e, "获取上传者列表失败")
            return []