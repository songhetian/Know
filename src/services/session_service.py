"""
会话管理服务
处理用户登录会话和单设备限制
"""

import logging
import secrets
import socket
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from src.models import User, LoginSession, OperationLog
from .base_service import BaseService


class SessionService(BaseService):
    """会话管理服务类"""
    
    def __init__(self):
        super().__init__()
        self.session_timeout = 3600  # 会话超时时间（秒）
    
    def create_session(self, user_id: int, device_info: str = None, 
                       ip_address: str = None, user_agent: str = None) -> Optional[str]:
        """
        创建登录会话
        
        Args:
            user_id: 用户ID
            device_info: 设备信息
            ip_address: IP地址
            user_agent: 用户代理
            
        Returns:
            会话令牌，失败返回None
        """
        try:
            with db_manager.get_session() as session:
                # 获取用户信息
                user = session.query(User).filter(User.id == user_id).first()
                if not user:
                    self.log_warning(f"用户 {user_id} 不存在")
                    return None
                
                # 检查设备限制
                active_sessions = session.query(LoginSession).filter(
                    and_(
                        LoginSession.user_id == user_id,
                        LoginSession.is_active == True
                    )
                ).all()
                
                # 如果超过设备限制，踢出最旧的会话
                if len(active_sessions) >= user.device_limit:
                    # 按最后活跃时间排序，踢出最旧的
                    oldest_session = min(active_sessions, key=lambda x: x.last_active_time)
                    oldest_session.is_active = False
                    self.log_info(f"踢出用户 {user_id} 的旧会话 {oldest_session.id}")
                
                # 生成会话令牌
                session_token = secrets.token_urlsafe(32)
                
                # 创建新会话
                new_session = LoginSession(
                    user_id=user_id,
                    session_token=session_token,
                    device_info=device_info or self.get_device_info(),
                    ip_address=ip_address or self.get_client_ip(),
                    user_agent=user_agent,
                    login_time=datetime.now(),
                    last_active_time=datetime.now(),
                    is_active=True
                )
                
                session.add(new_session)
                
                # 更新用户最后登录信息
                user.last_login_time = datetime.now()
                user.last_login_ip = ip_address or self.get_client_ip()
                
                session.commit()
                
                # 记录操作日志
                self.log_operation(user_id, 'login', f'登录成功，设备: {device_info}', ip_address)
                
                self.log_info(f"用户 {user_id} 创建新会话 {session_token[:8]}...")
                return session_token
                
        except Exception as e:
            self.log_error(e, f"创建会话失败")
            return None
    
    def validate_session(self, session_token: str) -> Optional[User]:
        """
        验证会话令牌
        
        Args:
            session_token: 会话令牌
            
        Returns:
            用户对象，验证失败返回None
        """
        try:
            with db_manager.get_session() as session:
                # 查找会话
                login_session = session.query(LoginSession).filter(
                    and_(
                        LoginSession.session_token == session_token,
                        LoginSession.is_active == True
                    )
                ).first()
                
                if not login_session:
                    self.log_warning(f"会话令牌无效: {session_token[:8]}...")
                    return None
                
                # 检查会话是否超时
                if self.is_session_expired(login_session):
                    login_session.is_active = False
                    session.commit()
                    self.log_warning(f"会话已过期: {session_token[:8]}...")
                    return None
                
                # 更新最后活跃时间
                login_session.last_active_time = datetime.now()
                session.commit()
                
                # 返回用户
                user = session.query(User).filter(User.id == login_session.user_id).first()
                
                # 检查用户是否被禁用
                if not user.is_active:
                    self.log_warning(f"用户 {user.id} 已被禁用")
                    return None
                
                return user
                
        except Exception as e:
            self.log_error(e, f"验证会话失败")
            return None
    
    def is_session_expired(self, login_session: LoginSession) -> bool:
        """检查会话是否过期"""
        if not login_session.last_active_time:
            return True
        
        elapsed = (datetime.now() - login_session.last_active_time).total_seconds()
        return elapsed > self.session_timeout
    
    def invalidate_session(self, session_token: str) -> bool:
        """
        使会话失效（登出）
        
        Args:
            session_token: 会话令牌
            
        Returns:
            是否成功
        """
        try:
            with db_manager.get_session() as session:
                login_session = session.query(LoginSession).filter(
                    LoginSession.session_token == session_token
                ).first()
                
                if login_session:
                    login_session.is_active = False
                    session.commit()
                    
                    # 记录操作日志
                    self.log_operation(
                        login_session.user_id,
                        'logout',
                        f'用户登出，设备: {login_session.device_info}',
                        login_session.ip_address
                    )
                    
                    self.log_info(f"会话 {session_token[:8]}... 已失效")
                    return True
                
                return False
                
        except Exception as e:
            self.log_error(e, f"使会话失效失败")
            return False
    
    def invalidate_all_sessions(self, user_id: int) -> bool:
        """
        使用户所有会话失效（强制登出）
        
        Args:
            user_id: 用户ID
            
        Returns:
            是否成功
        """
        try:
            with db_manager.get_session() as session:
                sessions = session.query(LoginSession).filter(
                    and_(
                        LoginSession.user_id == user_id,
                        LoginSession.is_active == True
                    )
                ).all()
                
                count = 0
                for s in sessions:
                    s.is_active = False
                    count += 1
                
                session.commit()
                
                # 记录操作日志
                self.log_operation(user_id, 'force_logout', f'强制登出所有设备，共 {count} 个会话')
                
                self.log_info(f"用户 {user_id} 的 {count} 个会话已失效")
                return True
                
        except Exception as e:
            self.log_error(e, f"使所有会话失效失败")
            return False
    
    def get_user_sessions(self, user_id: int) -> List[Dict[str, Any]]:
        """
        获取用户的所有活跃会话
        
        Args:
            user_id: 用户ID
            
        Returns:
            会话列表
        """
        try:
            with db_manager.get_session() as session:
                sessions = session.query(LoginSession).filter(
                    and_(
                        LoginSession.user_id == user_id,
                        LoginSession.is_active == True
                    )
                ).order_by(LoginSession.last_active_time.desc()).all()
                
                return [s.to_dict() for s in sessions]
                
        except Exception as e:
            self.log_error(e, f"获取用户会话失败")
            return []
    
    def get_all_active_sessions(self) -> List[Dict[str, Any]]:
        """获取所有活跃会话（管理员用）"""
        try:
            with db_manager.get_session() as session:
                sessions = session.query(LoginSession).filter(
                    LoginSession.is_active == True
                ).order_by(LoginSession.last_active_time.desc()).all()
                
                result = []
                for s in sessions:
                    session_dict = s.to_dict()
                    # 添加用户名
                    user = session.query(User).filter(User.id == s.user_id).first()
                    if user:
                        session_dict['username'] = user.username
                        session_dict['user_role'] = user.role
                    result.append(session_dict)
                
                return result
                
        except Exception as e:
            self.log_error(e, f"获取所有活跃会话失败")
            return []
    
    def cleanup_expired_sessions(self) -> int:
        """清理过期会话"""
        try:
            with db_manager.get_session() as session:
                # 查找过期会话
                expired_time = datetime.now() - timedelta(seconds=self.session_timeout)
                expired_sessions = session.query(LoginSession).filter(
                    and_(
                        LoginSession.is_active == True,
                        LoginSession.last_active_time < expired_time
                    )
                ).all()
                
                count = len(expired_sessions)
                for s in expired_sessions:
                    s.is_active = False
                
                session.commit()
                
                if count > 0:
                    self.log_info(f"清理了 {count} 个过期会话")
                
                return count
                
        except Exception as e:
            self.log_error(e, "清理过期会话失败")
            return 0
    
    def log_operation(self, user_id: int, operation_type: str, 
                      operation_detail: str = None, ip_address: str = None):
        """
        记录操作日志
        
        Args:
            user_id: 用户ID
            operation_type: 操作类型
            operation_detail: 操作详情
            ip_address: IP地址
        """
        try:
            with db_manager.get_session() as session:
                log = OperationLog(
                    user_id=user_id,
                    operation_type=operation_type,
                    operation_detail=operation_detail,
                    ip_address=ip_address or self.get_client_ip(),
                    operation_time=datetime.now()
                )
                session.add(log)
                session.commit()
                
        except Exception as e:
            self.log_error(e, "记录操作日志失败")
    
    def get_operation_logs(self, user_id: int = None, limit: int = 100) -> List[Dict[str, Any]]:
        """
        获取操作日志
        
        Args:
            user_id: 用户ID，None表示获取所有
            limit: 返回数量限制
            
        Returns:
            日志列表
        """
        try:
            with db_manager.get_session() as session:
                query = session.query(OperationLog)
                
                if user_id:
                    query = query.filter(OperationLog.user_id == user_id)
                
                logs = query.order_by(
                    OperationLog.operation_time.desc()
                ).limit(limit).all()
                
                result = []
                for log in logs:
                    log_dict = log.to_dict()
                    # 添加用户名
                    user = session.query(User).filter(User.id == log.user_id).first()
                    if user:
                        log_dict['username'] = user.username
                    result.append(log_dict)
                
                return result
                
        except Exception as e:
            self.log_error(e, "获取操作日志失败")
            return []
    
    def get_device_info(self) -> str:
        """获取设备信息"""
        import platform
        return f"{platform.system()} {platform.release()}"
    
    def get_client_ip(self) -> str:
        """获取客户端IP地址"""
        try:
            hostname = socket.gethostname()
            ip_address = socket.gethostbyname(hostname)
            return ip_address
        except:
            return "127.0.0.1"