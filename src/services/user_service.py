"""
用户服务
处理用户相关的业务逻辑
"""

import logging
from typing import Optional, List, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from src.models import User
from src.utils.security_utils import SecurityUtils
from .base_service import BaseService


class UserService(BaseService):
    """用户服务类"""
    
    def __init__(self):
        super().__init__()
        self.session_service = None  # 延迟初始化
    
    def set_session_service(self, session_service):
        """设置会话服务"""
        self.session_service = session_service
    
    def authenticate(self, username: str, password: str, device_info: str = None, 
                     ip_address: str = None, user_agent: str = None) -> Optional[Dict[str, Any]]:
        """
        验证用户登录并创建会话
        
        Args:
            username: 用户名
            password: 密码
            device_info: 设备信息
            ip_address: IP地址
            user_agent: 用户代理
            
        Returns:
            验证成功返回字典包含用户和会话令牌，失败返回None
        """
        with db_manager.get_session() as session:
            user = session.query(User).filter(
                and_(
                    User.username == username,
                    User.is_active == True
                )
            ).first()
            
            if user and SecurityUtils.verify_password(password, user.password_hash):
                # 更新最后登录时间
                user.last_login = int(datetime.now().timestamp())
                session.commit()
                
                # 创建会话
                if self.session_service:
                    session_token = self.session_service.create_session(
                        user.id, device_info, ip_address, user_agent
                    )
                    
                    self.log_info(f"用户 {username} 登录成功")
                    return {
                        'user': user,
                        'session_token': session_token
                    }
                else:
                    self.log_info(f"用户 {username} 登录成功（无会话服务）")
                    return {
                        'user': user,
                        'session_token': None
                    }
            
            self.log_warning(f"用户 {username} 登录失败")
            return None
    
    def create_user(self, username: str, password: str, email: str = None, 
                    full_name: str = None, role: str = 'user') -> Optional[User]:
        """
        创建新用户
        
        Args:
            username: 用户名
            password: 密码
            email: 邮箱
            full_name: 真实姓名
            role: 角色
            
        Returns:
            创建的用户对象，失败返回None
        """
        try:
            # 验证密码强度
            is_valid, error_msg = SecurityUtils.validate_password_strength(password)
            if not is_valid:
                self.log_warning(f"创建用户失败: {error_msg}")
                return None
            
            # 检查用户名是否已存在
            with db_manager.get_session() as session:
                existing_user = session.query(User).filter(User.username == username).first()
                if existing_user:
                    self.log_warning(f"用户名 {username} 已存在")
                    return None
                
                # 创建用户
                user = User(
                    username=username,
                    password_hash=SecurityUtils.hash_password(password),
                    email=email,
                    full_name=full_name,
                    role=role,
                    is_active=True
                )
                
                session.add(user)
                session.commit()
                session.refresh(user)
                
                self.log_info(f"用户 {username} 创建成功")
                return user
                
        except Exception as e:
            self.log_error(e, "创建用户失败")
            return None
    
    def update_user(self, user_id: int, **kwargs) -> Optional[User]:
        """
        更新用户信息
        
        Args:
            user_id: 用户ID
            **kwargs: 要更新的字段
            
        Returns:
            更新后的用户对象，失败返回None
        """
        try:
            with db_manager.get_session() as session:
                user = session.query(User).filter(User.id == user_id).first()
                if not user:
                    self.log_warning(f"用户ID {user_id} 不存在")
                    return None
                
                # 更新允许的字段
                allowed_fields = ['email', 'full_name', 'role', 'is_active']
                for key, value in kwargs.items():
                    if key in allowed_fields and value is not None:
                        setattr(user, key, value)
                
                session.commit()
                session.refresh(user)
                
                self.log_info(f"用户 {user.username} 信息更新成功")
                return user
                
        except Exception as e:
            self.log_error(e, f"更新用户 {user_id} 失败")
            return None
    
    def change_password(self, user_id: int, old_password: str, new_password: str) -> bool:
        """
        修改密码
        
        Args:
            user_id: 用户ID
            old_password: 旧密码
            new_password: 新密码
            
        Returns:
            是否修改成功
        """
        try:
            with db_manager.get_session() as session:
                user = session.query(User).filter(User.id == user_id).first()
                if not user:
                    self.log_warning(f"用户ID {user_id} 不存在")
                    return False
                
                # 验证旧密码
                if not SecurityUtils.verify_password(old_password, user.password_hash):
                    self.log_warning(f"用户 {user.username} 旧密码验证失败")
                    return False
                
                # 验证新密码强度
                is_valid, error_msg = SecurityUtils.validate_password_strength(new_password)
                if not is_valid:
                    self.log_warning(f"密码强度不足: {error_msg}")
                    return False
                
                # 更新密码
                user.password_hash = SecurityUtils.hash_password(new_password)
                session.commit()
                
                self.log_info(f"用户 {user.username} 密码修改成功")
                return True
                
        except Exception as e:
            self.log_error(e, f"修改用户 {user_id} 密码失败")
            return False
    
    def delete_user(self, user_id: int) -> bool:
        """
        删除用户（软删除，设置为不活跃）
        
        Args:
            user_id: 用户ID
            
        Returns:
            是否删除成功
        """
        try:
            with db_manager.get_session() as session:
                user = session.query(User).filter(User.id == user_id).first()
                if not user:
                    self.log_warning(f"用户ID {user_id} 不存在")
                    return False
                
                # 软删除
                user.is_active = False
                session.commit()
                
                # 使所有会话失效
                if self.session_service:
                    self.session_service.invalidate_all_sessions(user_id)
                
                self.log_info(f"用户 {user.username} 已删除")
                return True
                
        except Exception as e:
            self.log_error(e, f"删除用户 {user_id} 失败")
            return False
    
    def batch_delete_users(self, user_ids: List[int]) -> Dict[str, Any]:
        """
        批量删除用户
        
        Args:
            user_ids: 用户ID列表
            
        Returns:
            操作结果
        """
        try:
            success_count = 0
            failed_count = 0
            failed_users = []
            
            for user_id in user_ids:
                if self.delete_user(user_id):
                    success_count += 1
                else:
                    failed_count += 1
                    failed_users.append(str(user_id))
            
            result = {
                'success': success_count > 0,
                'success_count': success_count,
                'failed_count': failed_count,
                'failed_users': failed_users
            }
            
            self.log_info(f"批量删除用户: 成功 {success_count}, 失败 {failed_count}")
            return result
            
        except Exception as e:
            self.log_error(e, "批量删除用户失败")
            return {
                'success': False,
                'success_count': 0,
                'failed_count': len(user_ids),
                'failed_users': [str(uid) for uid in user_ids]
            }
    
    def batch_toggle_users(self, user_ids: List[int], activate: bool = True) -> Dict[str, Any]:
        """
        批量启用/禁用用户
        
        Args:
            user_ids: 用户ID列表
            activate: True启用，False禁用
            
        Returns:
            操作结果
        """
        try:
            success_count = 0
            failed_count = 0
            
            with db_manager.get_session() as session:
                for user_id in user_ids:
                    user = session.query(User).filter(User.id == user_id).first()
                    if user:
                        user.is_active = activate
                        
                        # 如果禁用用户，使所有会话失效
                        if not activate and self.session_service:
                            self.session_service.invalidate_all_sessions(user_id)
                        
                        success_count += 1
                    else:
                        failed_count += 1
                
                session.commit()
            
            action = "启用" if activate else "禁用"
            self.log_info(f"批量{action}用户: 成功 {success_count}, 失败 {failed_count}")
            
            return {
                'success': success_count > 0,
                'success_count': success_count,
                'failed_count': failed_count
            }
            
        except Exception as e:
            self.log_error(e, "批量切换用户状态失败")
            return {
                'success': False,
                'success_count': 0,
                'failed_count': len(user_ids)
            }
    
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """根据ID获取用户"""
        with db_manager.get_session() as session:
            return session.query(User).filter(User.id == user_id).first()
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """根据用户名获取用户"""
        with db_manager.get_session() as session:
            return session.query(User).filter(User.username == username).first()
    
    def get_all_users(self, is_active: bool = None, role: str = None) -> List[User]:
        """
        获取所有用户
        
        Args:
            is_active: 是否活跃（None表示全部）
            role: 角色筛选（None表示全部）
            
        Returns:
            用户列表
        """
        with db_manager.get_session() as session:
            query = session.query(User)
            
            if is_active is not None:
                query = query.filter(User.is_active == is_active)
            
            if role is not None:
                query = query.filter(User.role == role)
            
            return query.order_by(User.created_at.desc()).all()
    
    def get_user_count(self) -> int:
        """获取用户总数"""
        with db_manager.get_session() as session:
            return session.query(User).count()
    
    def is_admin(self, user_id: int) -> bool:
        """检查用户是否是管理员"""
        user = self.get_user_by_id(user_id)
        return user and user.is_admin()