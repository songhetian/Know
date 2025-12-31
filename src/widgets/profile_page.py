"""
用户个人中心页面
查看和修改个人信息
"""

import logging
from typing import Optional
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QGroupBox, QFormLayout, QMessageBox, QDialogButtonBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from datetime import datetime

from .base_page import BasePage


class ProfilePage(BasePage):
    """用户个人中心页面"""
    
    def __init__(self, user_service, config: dict = None):
        super().__init__(config)
        self.user_service = user_service
        
        self.init_ui()
        self.apply_styles()
    
    def init_ui(self):
        """初始化UI界面"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 头部
        header = self.create_header('个人中心', '查看和修改您的个人信息')
        layout.addWidget(header)
        
        # 用户信息区域
        info_group = QGroupBox('个人信息')
        info_layout = QFormLayout()
        info_layout.setSpacing(15)
        
        # 用户名（只读）
        self.username_label = QLabel('-')
        info_layout.addRow('用户名:', self.username_label)
        
        # 邮箱
        self.email_label = QLabel('-')
        info_layout.addRow('邮箱:', self.email_label)
        
        # 真实姓名
        self.fullname_label = QLabel('-')
        info_layout.addRow('真实姓名:', self.fullname_label)
        
        # 角色
        self.role_label = QLabel('-')
        info_layout.addRow('角色:', self.role_label)
        
        # 账号状态
        self.status_label = QLabel('-')
        info_layout.addRow('账号状态:', self.status_label)
        
        # 注册时间
        self.created_label = QLabel('-')
        info_layout.addRow('注册时间:', self.created_label)
        
        # 最后登录
        self.last_login_label = QLabel('-')
        info_layout.addRow('最后登录:', self.last_login_label)
        
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)
        
        # 修改密码区域
        password_group = QGroupBox('修改密码')
        password_layout = QFormLayout()
        password_layout.setSpacing(15)
        
        self.old_password = QLineEdit()
        self.old_password.setPlaceholderText('输入当前密码')
        self.old_password.setEchoMode(QLineEdit.EchoMode.Password)
        password_layout.addRow('当前密码:', self.old_password)
        
        self.new_password = QLineEdit()
        self.new_password.setPlaceholderText('输入新密码')
        self.new_password.setEchoMode(QLineEdit.EchoMode.Password)
        password_layout.addRow('新密码:', self.new_password)
        
        self.confirm_password = QLineEdit()
        self.confirm_password.setPlaceholderText('确认新密码')
        self.confirm_password.setEchoMode(QLineEdit.EchoMode.Password)
        password_layout.addRow('确认密码:', self.confirm_password)
        
        change_password_button = QPushButton('修改密码')
        change_password_button.clicked.connect(self.change_password)
        password_layout.addRow(change_password_button)
        
        password_group.setLayout(password_layout)
        layout.addWidget(password_group)
        
        # 编辑信息区域
        edit_group = QGroupBox('编辑信息')
        edit_layout = QFormLayout()
        edit_layout.setSpacing(15)
        
        self.edit_email = QLineEdit()
        self.edit_email.setPlaceholderText('输入邮箱')
        edit_layout.addRow('邮箱:', self.edit_email)
        
        self.edit_fullname = QLineEdit()
        self.edit_fullname.setPlaceholderText('输入真实姓名')
        edit_layout.addRow('真实姓名:', self.edit_fullname)
        
        save_info_button = QPushButton('保存信息')
        save_info_button.clicked.connect(self.save_info)
        edit_layout.addRow(save_info_button)
        
        edit_group.setLayout(edit_layout)
        layout.addWidget(edit_group)
        
        layout.addStretch()
        
        self.setLayout(layout)
    
    def set_current_user(self, user):
        """设置当前用户"""
        super().set_current_user(user)
        if user:
            self.load_user_info(user)
    
    def load_user_info(self, user):
        """加载用户信息"""
        self.username_label.setText(user.username)
        self.email_label.setText(user.email or '未设置')
        self.fullname_label.setText(user.full_name or '未设置')
        
        role_text = '管理员' if user.is_admin() else '普通用户'
        self.role_label.setText(role_text)
        
        status_text = '正常' if user.is_active else '已禁用'
        self.status_label.setText(status_text)
        if user.is_active:
            self.status_label.setStyleSheet('color: green;')
        else:
            self.status_label.setStyleSheet('color: red;')
        
        if user.created_at:
            self.created_label.setText(user.created_at.strftime('%Y-%m-%d %H:%M:%S'))
        
        if user.last_login:
            self.last_login_label.setText(datetime.fromtimestamp(user.last_login).strftime('%Y-%m-%d %H:%M:%S'))
        
        # 填充编辑框
        self.edit_email.setText(user.email or '')
        self.edit_fullname.setText(user.full_name or '')
    
    def change_password(self):
        """修改密码"""
        old_pwd = self.old_password.text()
        new_pwd = self.new_password.text()
        confirm_pwd = self.confirm_password.text()
        
        if not old_pwd:
            QMessageBox.warning(self, '提示', '请输入当前密码')
            return
        
        if not new_pwd:
            QMessageBox.warning(self, '提示', '请输入新密码')
            return
        
        if new_pwd != confirm_pwd:
            QMessageBox.warning(self, '提示', '两次输入的密码不一致')
            return
        
        try:
            success = self.user_service.change_password(
                self.current_user.id,
                old_pwd,
                new_pwd
            )
            
            if success:
                self.old_password.clear()
                self.new_password.clear()
                self.confirm_password.clear()
                QMessageBox.information(self, '成功', '密码修改成功')
            else:
                QMessageBox.warning(self, '失败', '密码修改失败，请检查当前密码是否正确')
                
        except Exception as e:
            self.logger.error(f"修改密码失败: {e}")
            QMessageBox.critical(self, '错误', f'修改密码失败: {str(e)}')
    
    def save_info(self):
        """保存用户信息"""
        email = self.edit_email.text().strip() or None
        full_name = self.edit_fullname.text().strip() or None
        
        try:
            user = self.user_service.update_user(
                self.current_user.id,
                email=email,
                full_name=full_name
            )
            
            if user:
                self.current_user = user
                self.load_user_info(user)
                QMessageBox.information(self, '成功', '个人信息已更新')
            else:
                QMessageBox.warning(self, '失败', '更新个人信息失败')
                
        except Exception as e:
            self.logger.error(f"更新个人信息失败: {e}")
            QMessageBox.critical(self, '错误', f'更新个人信息失败: {str(e)}')
    
    def refresh(self):
        """刷新页面"""
        if self.current_user:
            user = self.user_service.get_user_by_id(self.current_user.id)
            if user:
                self.current_user = user
                self.load_user_info(user)
    
    def apply_styles(self):
        """应用样式"""
        self.setStyleSheet("""
            QLineEdit {
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 8px 12px;
                background-color: white;
                font-size: 13px;
            }
            
            QLineEdit:focus {
                border: 2px solid #007ACC;
                padding: 7px 11px;
            }
            
            QLineEdit:read-only {
                background-color: #f5f5f5;
                color: #666;
            }
            
            QPushButton {
                background-color: #007ACC;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 20px;
                font-size: 13px;
            }
            
            QPushButton:hover {
                background-color: #005a9e;
            }
            
            QGroupBox {
                border: 1px solid #ddd;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
                font-weight: bold;
            }
            
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)