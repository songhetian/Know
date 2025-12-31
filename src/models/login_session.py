"""
登录会话模型
用于管理用户登录会话和单设备限制
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime

from .base import BaseModel


class LoginSession(BaseModel):
    """登录会话模型"""
    
    __tablename__ = 'login_sessions'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, comment='用户ID')
    session_token = Column(String(255), unique=True, nullable=False, comment='会话令牌')
    device_info = Column(String(255), comment='设备信息')
    ip_address = Column(String(45), comment='IP地址')
    user_agent = Column(String(500), comment='用户代理')
    login_time = Column(DateTime, default=datetime.now, nullable=False, comment='登录时间')
    last_active_time = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False, comment='最后活跃时间')
    is_active = Column(Boolean, default=True, comment='是否活跃')
    
    # 关系
    user = relationship('User', back_populates='sessions')
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'session_token': self.session_token,
            'device_info': self.device_info,
            'ip_address': self.ip_address,
            'user_agent': self.user_agent,
            'login_time': self.login_time.isoformat() if self.login_time else None,
            'last_active_time': self.last_active_time.isoformat() if self.last_active_time else None,
            'is_active': self.is_active
        }


class OperationLog(BaseModel):
    """操作日志模型"""
    
    __tablename__ = 'operation_logs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, comment='用户ID')
    operation_type = Column(String(50), nullable=False, comment='操作类型')
    operation_detail = Column(Text, comment='操作详情')
    ip_address = Column(String(45), comment='IP地址')
    operation_time = Column(DateTime, default=datetime.now, nullable=False, comment='操作时间')
    
    # 关系
    user = relationship('User', back_populates='operation_logs')
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'operation_type': self.operation_type,
            'operation_detail': self.operation_detail,
            'ip_address': self.ip_address,
            'operation_time': self.operation_time.isoformat() if self.operation_time else None
        }