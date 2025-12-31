"""
部门模型
用于组织架构管理
"""

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from .base import BaseModel


class Department(BaseModel):
    """部门模型"""
    
    __tablename__ = 'departments'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment='部门名称')
    code = Column(String(50), unique=True, nullable=False, comment='部门编码')
    parent_id = Column(Integer, ForeignKey('departments.id'), comment='父部门ID')
    description = Column(Text, comment='部门描述')
    manager_id = Column(Integer, ForeignKey('users.id'), comment='部门负责人ID')
    sort_order = Column(Integer, default=0, comment='排序')
    is_active = Column(Boolean, default=True, comment='是否启用')
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)
    
    # 关系
    parent = relationship('Department', remote_side=[id], backref='children')
    manager = relationship('User', foreign_keys=[manager_id], backref='managed_departments')
    users = relationship('User', back_populates='department')
    documents = relationship('Document', back_populates='department')
    permissions = relationship('DepartmentPermission', back_populates='department', cascade='all, delete-orphan')
    
    def to_dict(self, include_users=False):
        """转换为字典"""
        data = {
            'id': self.id,
            'name': self.name,
            'code': self.code,
            'parent_id': self.parent_id,
            'description': self.description,
            'manager_id': self.manager_id,
            'sort_order': self.sort_order,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
        
        if include_users:
            data['users'] = [user.to_dict() for user in self.users]
        
        return data


class DepartmentPermission(BaseModel):
    """部门权限模型"""
    
    __tablename__ = 'department_permissions'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    department_id = Column(Integer, ForeignKey('departments.id'), nullable=False, comment='部门ID')
    permission_type = Column(String(50), nullable=False, comment='权限类型')
    resource_type = Column(String(50), nullable=False, comment='资源类型')
    resource_id = Column(Integer, comment='资源ID')
    can_view = Column(Boolean, default=True, comment='是否可查看')
    can_edit = Column(Boolean, default=False, comment='是否可编辑')
    can_delete = Column(Boolean, default=False, comment='是否可删除')
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    
    # 关系
    department = relationship('Department', back_populates='permissions')
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'department_id': self.department_id,
            'permission_type': self.permission_type,
            'resource_type': self.resource_type,
            'resource_id': self.resource_id,
            'can_view': self.can_view,
            'can_edit': self.can_edit,
            'can_delete': self.can_delete,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }