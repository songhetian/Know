"""
用户模型
"""

from sqlalchemy import Column, Integer, String, Boolean, Enum, DateTime
from sqlalchemy.orm import relationship
from .base import Base, TimestampMixin


class User(Base, TimestampMixin):
    """用户表模型"""
    
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment='用户ID')
    username = Column(String(50), unique=True, nullable=False, index=True, comment='用户名')
    password_hash = Column(String(255), nullable=False, comment='密码哈希')
    email = Column(String(100), unique=True, nullable=True, index=True, comment='邮箱')
    full_name = Column(String(100), nullable=True, comment='真实姓名')
    role = Column(Enum('admin', 'user', name='user_role'), default='user', nullable=False, index=True, comment='角色')
    is_active = Column(Boolean, default=True, nullable=False, comment='是否激活')
    last_login = Column(Integer, nullable=True, comment='最后登录时间戳')
    device_limit = Column(Integer, default=1, comment='允许登录的设备数量')
    last_login_time = Column(DateTime, nullable=True, comment='最后登录时间')
    last_login_ip = Column(String(45), nullable=True, comment='最后登录IP')
    department_id = Column(Integer, ForeignKey('departments.id'), comment='所属部门ID')
    position = Column(String(50), comment='职位')
    
    # 关系
    sessions = relationship('LoginSession', back_populates='user', cascade='all, delete-orphan')
    operation_logs = relationship('OperationLog', back_populates='user', cascade='all, delete-orphan')
    quick_replies = relationship('QuickReply', back_populates='user', cascade='all, delete-orphan')
    favorites = relationship('Favorite', back_populates='user', cascade='all, delete-orphan')
    ratings = relationship('DocumentRating', back_populates='user', cascade='all, delete-orphan')
    department = relationship('Department', back_populates='users')
    
    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}', role='{self.role}')>"
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'full_name': self.full_name,
            'role': self.role,
            'is_active': self.is_active,
            'last_login': self.last_login,
            'device_limit': self.device_limit,
            'last_login_time': self.last_login_time.isoformat() if self.last_login_time else None,
            'last_login_ip': self.last_login_ip,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def is_admin(self):
        """是否是管理员"""
        return self.role == 'admin'