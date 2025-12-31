"""
部门管理服务
处理部门相关的业务逻辑
"""

import logging
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from src.models import Department, DepartmentPermission, User
from .base_service import BaseService


class DepartmentService(BaseService):
    """部门管理服务类"""
    
    def __init__(self):
        super().__init__()
    
    def create_department(self, name: str, code: str, parent_id: int = None,
                         description: str = None, manager_id: int = None) -> Optional[Department]:
        """
        创建部门
        
        Args:
            name: 部门名称
            code: 部门编码
            parent_id: 父部门ID
            description: 部门描述
            manager_id: 部门负责人ID
            
        Returns:
            创建的部门对象，失败返回None
        """
        try:
            with db_manager.get_session() as session:
                # 检查部门编码是否已存在
                existing = session.query(Department).filter(
                    Department.code == code
                ).first()
                
                if existing:
                    self.log_warning(f"部门编码 {code} 已存在")
                    return None
                
                # 创建部门
                department = Department(
                    name=name,
                    code=code,
                    parent_id=parent_id,
                    description=description,
                    manager_id=manager_id,
                    is_active=True
                )
                
                session.add(department)
                session.commit()
                session.refresh(department)
                
                self.log_info(f"创建部门成功: {name}")
                return department
                
        except Exception as e:
            self.log_error(e, f"创建部门失败: {name}")
            return None
    
    def update_department(self, department_id: int, **kwargs) -> bool:
        """
        更新部门信息
        
        Args:
            department_id: 部门ID
            **kwargs: 要更新的字段
            
        Returns:
            是否更新成功
        """
        try:
            with db_manager.get_session() as session:
                department = session.query(Department).filter(
                    Department.id == department_id
                ).first()
                
                if not department:
                    self.log_warning(f"部门ID {department_id} 不存在")
                    return False
                
                # 更新字段
                for key, value in kwargs.items():
                    if hasattr(department, key) and value is not None:
                        setattr(department, key, value)
                
                session.commit()
                self.log_info(f"更新部门成功: {department_id}")
                return True
                
        except Exception as e:
            self.log_error(e, f"更新部门失败: {department_id}")
            return False
    
    def delete_department(self, department_id: int) -> bool:
        """
        删除部门（软删除）
        
        Args:
            department_id: 部门ID
            
        Returns:
            是否删除成功
        """
        try:
            with db_manager.get_session() as session:
                department = session.query(Department).filter(
                    Department.id == department_id
                ).first()
                
                if not department:
                    self.log_warning(f"部门ID {department_id} 不存在")
                    return False
                
                # 检查是否有子部门
                children = session.query(Department).filter(
                    Department.parent_id == department_id,
                    Department.is_active == True
                ).count()
                
                if children > 0:
                    self.log_warning(f"部门 {department_id} 有子部门，无法删除")
                    return False
                
                # 检查是否有用户
                users = session.query(User).filter(
                    User.department_id == department_id
                ).count()
                
                if users > 0:
                    self.log_warning(f"部门 {department_id} 有用户，无法删除")
                    return False
                
                # 软删除
                department.is_active = False
                session.commit()
                
                self.log_info(f"删除部门成功: {department_id}")
                return True
                
        except Exception as e:
            self.log_error(e, f"删除部门失败: {department_id}")
            return False
    
    def get_all_departments(self, include_inactive: bool = False) -> List[Department]:
        """
        获取所有部门
        
        Args:
            include_inactive: 是否包含已禁用的部门
            
        Returns:
            部门列表
        """
        try:
            with db_manager.get_session() as session:
                query = session.query(Department)
                
                if not include_inactive:
                    query = query.filter(Department.is_active == True)
                
                return query.order_by(Department.sort_order).all()
                
        except Exception as e:
            self.log_error(e, "获取部门列表失败")
            return []
    
    def get_department_tree(self) -> List[Dict[str, Any]]:
        """
        获取部门树形结构
        
        Returns:
            部门树列表
        """
        try:
            departments = self.get_all_departments()
            
            # 构建树形结构
            dept_map = {d.id: {**d.to_dict(), 'children': []} for d in departments}
            root_departments = []
            
            for dept in departments:
                dept_dict = dept_map[dept.id]
                
                if dept.parent_id is None:
                    root_departments.append(dept_dict)
                elif dept.parent_id in dept_map:
                    dept_map[dept.parent_id]['children'].append(dept_dict)
            
            return root_departments
            
        except Exception as e:
            self.log_error(e, "获取部门树失败")
            return []
    
    def get_department_users(self, department_id: int) -> List[User]:
        """
        获取部门用户
        
        Args:
            department_id: 部门ID
            
        Returns:
            用户列表
        """
        try:
            with db_manager.get_session() as session:
                return session.query(User).filter(
                    User.department_id == department_id,
                    User.is_active == True
                ).all()
                
        except Exception as e:
            self.log_error(e, f"获取部门 {department_id} 用户失败")
            return []
    
    def batch_create_departments(self, departments_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        批量创建部门
        
        Args:
            departments_data: 部门数据列表
            
        Returns:
            操作结果
        """
        try:
            success_count = 0
            failed_count = 0
            failed_depts = []
            
            for data in departments_data:
                result = self.create_department(
                    name=data.get('name'),
                    code=data.get('code'),
                    parent_id=data.get('parent_id'),
                    description=data.get('description'),
                    manager_id=data.get('manager_id')
                )
                
                if result:
                    success_count += 1
                else:
                    failed_count += 1
                    failed_depts.append(data.get('name', 'Unknown'))
            
            return {
                'success': success_count > 0,
                'success_count': success_count,
                'failed_count': failed_count,
                'failed_departments': failed_depts
            }
            
        except Exception as e:
            self.log_error(e, "批量创建部门失败")
            return {
                'success': False,
                'success_count': 0,
                'failed_count': len(departments_data),
                'failed_departments': [d.get('name', 'Unknown') for d in departments_data]
            }
    
    def batch_toggle_departments(self, department_ids: List[int], activate: bool = True) -> Dict[str, Any]:
        """
        批量启用/禁用部门
        
        Args:
            department_ids: 部门ID列表
            activate: True启用，False禁用
            
        Returns:
            操作结果
        """
        try:
            success_count = 0
            failed_count = 0
            
            with db_manager.get_session() as session:
                for dept_id in department_ids:
                    department = session.query(Department).filter(
                        Department.id == dept_id
                    ).first()
                    
                    if department:
                        department.is_active = activate
                        success_count += 1
                    else:
                        failed_count += 1
                
                session.commit()
            
            action = "启用" if activate else "禁用"
            self.log_info(f"批量{action}部门: 成功 {success_count}, 失败 {failed_count}")
            
            return {
                'success': success_count > 0,
                'success_count': success_count,
                'failed_count': failed_count
            }
            
        except Exception as e:
            self.log_error(e, "批量切换部门状态失败")
            return {
                'success': False,
                'success_count': 0,
                'failed_count': len(department_ids)
            }