"""
文档模型
"""

from sqlalchemy import Column, Integer, String, Text, BigInteger, Boolean, ForeignKey, DateTime, LargeBinary
from sqlalchemy.orm import relationship
from sqlalchemy import func
from .base import Base, TimestampMixin


class Document(Base, TimestampMixin):
    """文档表模型"""
    
    __tablename__ = 'documents'
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment='文档ID')
    title = Column(String(255), nullable=False, index=True, comment='文档标题')
    filename = Column(String(255), nullable=False, index=True, comment='文件名')
    file_path = Column(String(500), nullable=False, comment='文件路径')
    file_size = Column(BigInteger, nullable=False, comment='文件大小（字节）')
    file_type = Column(String(20), nullable=False, index=True, comment='文件类型')
    mime_type = Column(String(100), nullable=True, comment='MIME类型')
    description = Column(Text, nullable=True, comment='文档描述')
    uploaded_by = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True, comment='上传者ID')
    upload_time = Column(DateTime, default=func.now(), nullable=False, index=True, comment='上传时间')
    last_modified = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False, comment='最后修改时间')
    is_deleted = Column(Boolean, default=False, nullable=False, index=True, comment='是否已删除')
    thumbnail_path = Column(String(500), nullable=True, comment='缩略图路径')
    download_count = Column(Integer, default=0, nullable=False, comment='下载次数')
    department_id = Column(Integer, ForeignKey('departments.id'), comment='所属部门ID')
    is_public = Column(Boolean, default=True, nullable=False, comment='是否公开（1=公开，0=仅本部门）')
    
    # 关系
    content = relationship('DocumentContent', back_populates='document', uselist=False, cascade='all, delete-orphan')
    tags = relationship('DocumentTag', back_populates='document', cascade='all, delete-orphan')
    uploader = relationship('User', foreign_keys=[uploaded_by])
    favorites = relationship('Favorite', back_populates='document', cascade='all, delete-orphan')
    ratings = relationship('DocumentRating', back_populates='document', cascade='all, delete-orphan')
    department = relationship('Department', back_populates='documents')
    
    def __repr__(self):
        return f"<Document(id={self.id}, title='{self.title}', filename='{self.filename}')>"
    
    def to_dict(self, include_tags=False):
        """转换为字典"""
        data = {
            'id': self.id,
            'title': self.title,
            'filename': self.filename,
            'file_path': self.file_path,
            'file_size': self.file_size,
            'file_type': self.file_type,
            'mime_type': self.mime_type,
            'description': self.description,
            'uploaded_by': self.uploaded_by,
            'upload_time': self.upload_time.isoformat() if self.upload_time else None,
            'last_modified': self.last_modified.isoformat() if self.last_modified else None,
            'is_deleted': self.is_deleted,
            'thumbnail_path': self.thumbnail_path,
            'download_count': self.download_count,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_tags:
            data['tags'] = [tag.tag.to_dict() for tag in self.tags]
        
        return data


class DocumentContent(Base, TimestampMixin):
    """文档内容表模型"""
    
    __tablename__ = 'document_content'
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment='内容ID')
    document_id = Column(Integer, ForeignKey('documents.id', ondelete='CASCADE'), unique=True, nullable=False, comment='文档ID')
    content = Column(Text, nullable=False, comment='文档内容')
    content_text = Column(Text, nullable=False, comment='纯文本内容（用于搜索）')
    
    # 关系
    document = relationship('Document', back_populates='content')
    
    def __repr__(self):
        return f"<DocumentContent(id={self.id}, document_id={self.document_id})>"
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'document_id': self.document_id,
            'content': self.content,
            'content_text': self.content_text,
            'extracted_at': self.created_at.isoformat() if self.created_at else None
        }


class DocumentTag(Base, TimestampMixin):
    """文档标签关联表模型"""
    
    __tablename__ = 'document_tags'
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment='关联ID')
    document_id = Column(Integer, ForeignKey('documents.id', ondelete='CASCADE'), nullable=False, index=True, comment='文档ID')
    tag_id = Column(Integer, ForeignKey('tags.id', ondelete='CASCADE'), nullable=False, index=True, comment='标签ID')
    
    # 关系
    document = relationship('Document', back_populates='tags')
    tag = relationship('Tag')
    
    def __repr__(self):
        return f"<DocumentTag(document_id={self.document_id}, tag_id={self.tag_id})>"
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'document_id': self.document_id,
            'tag_id': self.tag_id,
            'tag': self.tag.to_dict() if self.tag else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }