"""
用户管理页面
管理员管理用户账户
"""

import logging
from typing import Optional, List
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QComboBox, QTableWidget, QTableWidgetItem, 
    QHeaderView, QMessageBox, QAbstractItemView, QGroupBox,
    QFormLayout, QDialog, QDialogButtonBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from datetime import datetime

from .base_page import BasePage


class UsersPage(BasePage):
    """用户管理页面"""
    
    def __init__(self, user_service, config: dict = None):
        super().__init__(config)
        self.user_service = user_service
        self.current_users = []
        
        self.init_ui()
        self.apply_styles()
    
    def init_ui(self):
        """初始化UI界面"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 头部
        header = self.create_header('用户管理', '管理系统用户账户')
        layout.addWidget(header)
        
        # 添加用户区域
        create_widget = QGroupBox('添加新用户')
        create_layout = QFormLayout()
        create_layout.setSpacing(10)
        
        self.new_username = QLineEdit()
        self.new_username.setPlaceholderText('输入用户名')
        create_layout.addRow('用户名:', self.new_username)
        
        self.new_password = QLineEdit()
        self.new_password.setPlaceholderText('输入密码')
        self.new_password.setEchoMode(QLineEdit.EchoMode.Password)
        create_layout.addRow('密码:', self.new_password)
        
        self.new_email = QLineEdit()
        self.new_email.setPlaceholderText('输入邮箱（可选）')
        create_layout.addRow('邮箱:', self.new_email)
        
        self.new_fullname = QLineEdit()
        self.new_fullname.setPlaceholderText('输入真实姓名（可选）')
        create_layout.addRow('真实姓名:', self.new_fullname)
        
        self.new_department = QComboBox()
        self.new_department.addItem('无部门', None)
        create_layout.addRow('部门:', self.new_department)
        
        self.new_position = QLineEdit()
        self.new_position.setPlaceholderText('输入职位（可选）')
        create_layout.addRow('职位:', self.new_position)
        
        self.new_role = QComboBox()
        self.new_role.addItem('普通用户', 'user')
        self.new_role.addItem('管理员', 'admin')
        create_layout.addRow('角色:', self.new_role)
        
        add_button = QPushButton('添加用户')
        add_button.clicked.connect(self.add_user)
        create_layout.addRow(add_button)
        
        create_widget.setLayout(create_layout)
        layout.addWidget(create_widget)
        
        # 操作按钮
        button_layout = QHBoxLayout()
        
        refresh_button = QPushButton('刷新')
        refresh_button.clicked.connect(self.refresh)
        button_layout.addWidget(refresh_button)
        
        button_layout.addStretch()
        
        self.edit_button = QPushButton('编辑选中')
        self.edit_button.clicked.connect(self.edit_selected_user)
        self.edit_button.setEnabled(False)
        button_layout.addWidget(self.edit_button)
        
        self.delete_button = QPushButton('删除选中')
        self.delete_button.clicked.connect(self.delete_selected_user)
        self.delete_button.setEnabled(False)
        button_layout.addWidget(self.delete_button)
        
        layout.addLayout(button_layout)
        
        # 用户列表
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            'ID', '用户名', '邮箱', '真实姓名', '角色', '部门', '职位', '状态'
        ])
        
        # 设置表格属性
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        
        # 设置列宽
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        
        # 连接选择变化信号
        self.table.itemSelectionChanged.connect(self.on_selection_changed)
        
        layout.addWidget(self.table, 1)
        
        # 统计信息
        self.stats_label = QLabel('共 0 个用户')
        layout.addWidget(self.stats_label)
        
        self.setLayout(layout)
        
        # 加载数据
        self.load_departments()
        self.load_users()
    
    def load_departments(self):
        """加载部门列表"""
        try:
            if hasattr(self.user_service, 'department_service') and self.user_service.department_service:
                departments = self.user_service.department_service.get_all_departments()
                self.new_department.clear()
                self.new_department.addItem('无部门', None)
                for dept in departments:
                    self.new_department.addItem(dept.name, dept.id)
        except Exception as e:
            self.logger.error(f"加载部门列表失败: {e}")
    
    def load_users(self):
        """加载用户列表"""
        try:
            users = self.user_service.get_all_users()
            self.current_users = users
            self.display_users(users)
        except Exception as e:
            self.logger.error(f"加载用户列表失败: {e}")
            QMessageBox.critical(self, '错误', f'加载用户列表失败: {str(e)}')
    
    def display_users(self, users: List):
        """显示用户列表"""
        self.table.setRowCount(0)
        
        for user in users:
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            # ID
            self.table.setItem(row, 0, QTableWidgetItem(str(user.id)))
            
            # 用户名
            self.table.setItem(row, 1, QTableWidgetItem(user.username))
            
            # 邮箱
            self.table.setItem(row, 2, QTableWidgetItem(user.email or '-'))
            
            # 真实姓名
            self.table.setItem(row, 3, QTableWidgetItem(user.full_name or '-'))
            
            # 角色
            role_text = '管理员' if user.role == 'admin' else '普通用户'
            self.table.setItem(row, 4, QTableWidgetItem(role_text))
            
            # 部门
            department_name = '-'
            if user.department:
                department_name = user.department.name
            self.table.setItem(row, 5, QTableWidgetItem(department_name))
            
            # 职位
            self.table.setItem(row, 6, QTableWidgetItem(user.position or '-'))
            
            # 状态
            status_text = '活跃' if user.is_active else '禁用'
            status_item = QTableWidgetItem(status_text)
            if user.is_active:
                status_item.setForeground(Qt.GlobalColor.green)
            else:
                status_item.setForeground(Qt.GlobalColor.red)
            self.table.setItem(row, 7, status_item)
        
        self.stats_label.setText(f'共 {len(users)} 个用户')
    
    def add_user(self):
        """添加用户"""
        username = self.new_username.text().strip()
        password = self.new_password.text()
        email = self.new_email.text().strip() or None
        full_name = self.new_fullname.text().strip() or None
        department_id = self.new_department.currentData()
        position = self.new_position.text().strip() or None
        role = self.new_role.currentData()
        
        if not username:
            QMessageBox.warning(self, '提示', '请输入用户名')
            return
        
        if not password:
            QMessageBox.warning(self, '提示', '请输入密码')
            return
        
        try:
            user = self.user_service.create_user(
                username=username,
                password=password,
                email=email,
                full_name=full_name,
                department_id=department_id,
                position=position,
                role=role
            )
            
            if user:
                # 清空输入
                self.new_username.clear()
                self.new_password.clear()
                self.new_email.clear()
                self.new_fullname.clear()
                self.new_position.clear()
                
                self.load_users()
                QMessageBox.information(self, '成功', f'用户 "{username}" 创建成功')
            else:
                QMessageBox.warning(self, '失败', '创建用户失败')
                
        except Exception as e:
            self.logger.error(f"创建用户失败: {e}")
            QMessageBox.critical(self, '错误', f'创建用户失败: {str(e)}')
    
    def edit_selected_user(self):
        """编辑选中的用户"""
        current_row = self.table.currentRow()
        if current_row < 0:
            return
        
        user_id = int(self.table.item(current_row, 0).text())
        user = self.user_service.get_user_by_id(user_id)
        
        if user:
            dialog = UserEditDialog(user, self.user_service, self)
            if dialog.exec():
                self.load_users()
    
    def delete_selected_user(self):
        """删除选中的用户"""
        current_row = self.table.currentRow()
        if current_row < 0:
            return
        
        user_id = int(self.table.item(current_row, 0).text())
        username = self.table.item(current_row, 1).text()
        
        # 不允许删除自己
        if self.current_user and user_id == self.current_user.id:
            QMessageBox.warning(self, '警告', '不能删除当前登录的用户')
            return
        
        reply = QMessageBox.question(
            self,
            '确认删除',
            f'确定要删除用户 "{username}" 吗？',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                success = self.user_service.delete_user(user_id)
                if success:
                    self.load_users()
                    QMessageBox.information(self, '成功', '用户已删除')
                else:
                    QMessageBox.warning(self, '失败', '删除用户失败')
            except Exception as e:
                self.logger.error(f"删除用户失败: {e}")
                QMessageBox.critical(self, '错误', f'删除用户失败: {str(e)}')
    
    def on_selection_changed(self):
        """选择变化事件"""
        has_selection = self.table.currentRow() >= 0
        self.edit_button.setEnabled(has_selection)
        self.delete_button.setEnabled(has_selection)
    
    def refresh(self):
        """刷新页面"""
        self.load_departments()
        self.load_users()
    
    def apply_styles(self):
        """应用样式"""
        self.setStyleSheet("""
            QLineEdit, QComboBox {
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
            
            QPushButton {
                background-color: #007ACC;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 16px;
                font-size: 13px;
            }
            
            QPushButton:hover {
                background-color: #005a9e;
            }
            
            QPushButton:disabled {
                background-color: #ccc;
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
            
            QTableWidget {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 5px;
                gridline-color: #f0f0f0;
            }
            
            QTableWidget::item {
                padding: 5px;
            }
            
            QTableWidget::item:selected {
                background-color: #007ACC;
                color: white;
            }
            
            QHeaderView::section {
                background-color: #f5f5f5;
                padding: 8px;
                border: none;
                border-bottom: 1px solid #ddd;
                font-weight: bold;
            }
        """)


class UserEditDialog(QDialog):
    """用户编辑对话框"""
    
    def __init__(self, user, user_service, parent=None):
        super().__init__(parent)
        self.user = user
        self.user_service = user_service
        
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle('编辑用户')
        self.setMinimumWidth(350)
        
        layout = QFormLayout()
        layout.setSpacing(10)
        
        # 用户名（只读）
        username_input = QLineEdit(self.user.username)
        username_input.setReadOnly(True)
        layout.addRow('用户名:', username_input)
        
        # 邮箱
        self.email_input = QLineEdit(self.user.email or '')
        layout.addRow('邮箱:', self.email_input)
        
        # 真实姓名
        self.fullname_input = QLineEdit(self.user.full_name or '')
        layout.addRow('真实姓名:', self.fullname_input)
        
        # 部门
        self.department_combo = QComboBox()
        self.department_combo.addItem('无部门', None)
        if hasattr(self.user_service, 'department_service') and self.user_service.department_service:
            departments = self.user_service.department_service.get_all_departments()
            for dept in departments:
                self.department_combo.addItem(dept.name, dept.id)
        if self.user.department_id:
            self.department_combo.setCurrentData(self.user.department_id)
        layout.addRow('部门:', self.department_combo)
        
        # 职位
        self.position_input = QLineEdit(self.user.position or '')
        layout.addRow('职位:', self.position_input)
        
        # 角色
        self.role_combo = QComboBox()
        self.role_combo.addItem('普通用户', 'user')
        self.role_combo.addItem('管理员', 'admin')
        self.role_combo.setCurrentData(self.user.role)
        layout.addRow('角色:', self.role_combo)
        
        # 状态
        from PyQt6.QtWidgets import QCheckBox
        self.active_check = QCheckBox('启用账户')
        self.active_check.setChecked(self.user.is_active)
        layout.addRow('状态:', self.active_check)
        
        # 按钮
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
        
        self.setLayout(layout)
    
    def accept(self):
        """确认"""
        email = self.email_input.text().strip() or None
        full_name = self.fullname_input.text().strip() or None
        department_id = self.department_combo.currentData()
        position = self.position_input.text().strip() or None
        role = self.role_combo.currentData()
        is_active = self.active_check.isChecked()
        
        try:
            self.user_service.update_user(
                self.user.id,
                email=email,
                full_name=full_name,
                department_id=department_id,
                position=position,
                role=role,
                is_active=is_active
            )
            super().accept()
        except Exception as e:
            QMessageBox.critical(self, '错误', f'更新用户失败: {str(e)}')