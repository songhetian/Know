"""
部门管理页面
组织架构管理
"""

import logging
from typing import Optional
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QComboBox, QListWidget, QListWidgetItem,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QAbstractItemView, QMenu, QGroupBox, QGridLayout,
    QCheckBox, QTreeWidget, QTreeWidgetItem, QDialog, QTextEdit
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from .base_page import BasePage


class DepartmentPage(BasePage):
    """部门管理页面"""
    
    def __init__(self, department_service, config: dict = None):
        super().__init__(config)
        self.department_service = department_service
        self.current_departments = []
        
        self.init_ui()
        self.apply_styles()
        self.load_departments()
    
    def init_ui(self):
        """初始化UI界面"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 头部
        header = self.create_header('部门管理', '管理组织架构和部门权限')
        layout.addWidget(header)
        
        # 主内容区域
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 左侧：部门树
        left_widget = QWidget()
        left_layout = QVBoxLayout()
        left_layout.setSpacing(10)
        
        # 部门树
        self.department_tree = QTreeWidget()
        self.department_tree.setHeaderLabels(['部门名称', '编码', '负责人', '人数'])
        self.department_tree.itemClicked.connect(self.on_department_selected)
        left_layout.addWidget(self.department_tree, 1)
        
        # 操作按钮
        button_layout = QHBoxLayout()
        
        new_button = QPushButton('➕ 新建部门')
        new_button.clicked.connect(self.new_department)
        button_layout.addWidget(new_button)
        
        edit_button = QPushButton('✏️ 编辑')
        edit_button.clicked.connect(self.edit_department)
        button_layout.addWidget(edit_button)
        
        delete_button = QPushButton('🗑️ 删除')
        delete_button.clicked.connect(self.delete_department)
        button_layout.addWidget(delete_button)
        
        button_layout.addStretch()
        
        refresh_button = QPushButton('🔄 刷新')
        refresh_button.clicked.connect(self.load_departments)
        button_layout.addWidget(refresh_button)
        
        left_layout.addLayout(button_layout)
        
        left_widget.setLayout(left_layout)
        splitter.addWidget(left_widget)
        
        # 右侧：部门详情和用户列表
        right_widget = QWidget()
        right_layout = QVBoxLayout()
        right_layout.setSpacing(10)
        
        # 部门信息
        info_group = QGroupBox('部门信息')
        info_layout = QGridLayout()
        info_layout.setSpacing(10)
        
        info_layout.addWidget(QLabel('部门名称:'), 0, 0)
        self.name_label = QLabel('-')
        info_layout.addWidget(self.name_label, 0, 1)
        
        info_layout.addWidget(QLabel('部门编码:'), 1, 0)
        self.code_label = QLabel('-')
        info_layout.addWidget(self.code_label, 1, 1)
        
        info_layout.addWidget(QLabel('部门描述:'), 2, 0)
        self.description_label = QLabel('-')
        self.description_label.setWordWrap(True)
        info_layout.addWidget(self.description_label, 2, 1)
        
        info_layout.addWidget(QLabel('负责人:'), 3, 0)
        self.manager_label = QLabel('-')
        info_layout.addWidget(self.manager_label, 3, 1)
        
        info_layout.addWidget(QLabel('状态:'), 4, 0)
        self.status_label = QLabel('-')
        info_layout.addWidget(self.status_label, 4, 1)
        
        info_group.setLayout(info_layout)
        right_layout.addWidget(info_group)
        
        # 部门用户列表
        users_group = QGroupBox('部门成员')
        users_layout = QVBoxLayout()
        
        # 用户列表
        self.users_table = QTableWidget()
        self.users_table.setColumnCount(4)
        self.users_table.setHorizontalHeaderLabels(['用户名', '职位', '邮箱', '状态'])
        
        self.users_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.users_table.setAlternatingRowColors(True)
        self.users_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        
        header = self.users_table.horizontalHeader()
        header.setStretchLastSection(True)
        
        users_layout.addWidget(self.users_table, 1)
        
        users_group.setLayout(users_layout)
        right_layout.addWidget(users_group, 1)
        
        right_widget.setLayout(right_layout)
        splitter.addWidget(right_widget)
        
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)
        
        layout.addWidget(splitter, 1)
        
        self.setLayout(layout)
    
    def load_departments(self):
        """加载部门列表"""
        try:
            departments = self.department_service.get_all_departments()
            self.current_departments = departments
            self.display_department_tree()
        except Exception as e:
            self.logger.error(f"加载部门列表失败: {e}")
            QMessageBox.critical(self, '错误', f'加载部门列表失败: {str(e)}')
    
    def display_department_tree(self):
        """显示部门树"""
        self.department_tree.clear()
        
        # 构建树形结构
        dept_map = {d.id: d for d in self.current_departments}
        root_items = {}
        
        for dept in self.current_departments:
            item = QTreeWidgetItem([
                dept.name,
                dept.code,
                dept.manager.username if dept.manager else '-',
                str(len(dept.users)) if dept.users else '0'
            ])
            item.setData(0, Qt.ItemDataRole.UserRole, dept.id)
            
            if dept.parent_id is None or dept.parent_id not in dept_map:
                self.department_tree.addTopLevelItem(item)
                root_items[dept.id] = item
            else:
                if dept.parent_id in root_items:
                    root_items[dept.parent_id].addChild(item)
    
    def on_department_selected(self, item, column):
        """选中部门"""
        dept_id = item.data(0, Qt.ItemDataRole.UserRole)
        self.display_department_info(dept_id)
        self.display_department_users(dept_id)
    
    def display_department_info(self, dept_id: int):
        """显示部门信息"""
        dept = next((d for d in self.current_departments if d.id == dept_id), None)
        
        if dept:
            self.name_label.setText(dept.name)
            self.code_label.setText(dept.code)
            self.description_label.setText(dept.description or '-')
            self.manager_label.setText(dept.manager.username if dept.manager else '-')
            self.status_label.setText('启用' if dept.is_active else '禁用')
        else:
            self.name_label.setText('-')
            self.code_label.setText('-')
            self.description_label.setText('-')
            self.manager_label.setText('-')
            self.status_label.setText('-')
    
    def display_department_users(self, dept_id: int):
        """显示部门用户"""
        try:
            users = self.department_service.get_department_users(dept_id)
            
            self.users_table.setRowCount(0)
            
            for user in users:
                row = self.users_table.rowCount()
                self.users_table.insertRow(row)
                
                self.users_table.setItem(row, 0, QTableWidgetItem(user.username))
                self.users_table.setItem(row, 1, QTableWidgetItem(user.position or '-'))
                self.users_table.setItem(row, 2, QTableWidgetItem(user.email or '-'))
                
                status_item = QTableWidgetItem('启用' if user.is_active else '禁用')
                if user.is_active:
                    status_item.setForeground(Qt.GlobalColor.green)
                else:
                    status_item.setForeground(Qt.GlobalColor.red)
                self.users_table.setItem(row, 3, status_item)
            
        except Exception as e:
            self.logger.error(f"加载部门用户失败: {e}")
    
    def new_department(self):
        """新建部门"""
        dialog = DepartmentDialog(self.department_service, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_departments()
            QMessageBox.information(self, '成功', '部门创建成功')
    
    def edit_department(self):
        """编辑部门"""
        current_item = self.department_tree.currentItem()
        if not current_item:
            QMessageBox.warning(self, '提示', '请先选择要编辑的部门')
            return
        
        dept_id = current_item.data(0, Qt.ItemDataRole.UserRole)
        dialog = DepartmentDialog(self.department_service, self, dept_id)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_departments()
            QMessageBox.information(self, '成功', '部门更新成功')
    
    def delete_department(self):
        """删除部门"""
        current_item = self.department_tree.currentItem()
        if not current_item:
            QMessageBox.warning(self, '提示', '请先选择要删除的部门')
            return
        
        dept_id = current_item.data(0, Qt.ItemDataRole.UserRole)
        dept_name = current_item.text(0)
        
        reply = QMessageBox.question(
            self,
            '确认删除',
            f'确定要删除部门 "{dept_name}" 吗？',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            if self.department_service.delete_department(dept_id):
                QMessageBox.information(self, '成功', '部门已删除')
                self.load_departments()
            else:
                QMessageBox.warning(self, '警告', '无法删除该部门（可能有子部门或用户）')
    
    def refresh(self):
        """刷新页面"""
        self.load_departments()


class DepartmentDialog(QDialog):
    """部门编辑对话框"""
    
    def __init__(self, department_service, parent=None, department_id=None):
        super().__init__(parent)
        self.department_service = department_service
        self.department_id = department_id
        
        self.init_ui()
        self.load_data()
    
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle('部门信息')
        self.setMinimumWidth(400)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # 部门名称
        layout.addWidget(QLabel('部门名称 *'))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText('请输入部门名称')
        layout.addWidget(self.name_input)
        
        # 部门编码
        layout.addWidget(QLabel('部门编码 *'))
        self.code_input = QLineEdit()
        self.code_input.setPlaceholderText('请输入部门编码')
        layout.addWidget(self.code_input)
        
        # 父部门
        layout.addWidget(QLabel('上级部门'))
        self.parent_combo = QComboBox()
        self.parent_combo.addItem('无（顶级部门）', None)
        layout.addWidget(self.parent_combo)
        
        # 部门描述
        layout.addWidget(QLabel('部门描述'))
        self.description_input = QTextEdit()
        self.description_input.setMaximumHeight(100)
        self.description_input.setPlaceholderText('请输入部门描述')
        layout.addWidget(self.description_input)
        
        # 按钮
        button_layout = QHBoxLayout()
        
        save_button = QPushButton('保存')
        save_button.clicked.connect(self.save)
        button_layout.addWidget(save_button)
        
        cancel_button = QPushButton('取消')
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(cancel_button)
        
        layout.addLayout(button_layout)
        self.setLayout(layout)
    
    def load_data(self):
        """加载数据"""
        # 加载父部门列表
        departments = self.department_service.get_all_departments()
        for dept in departments:
            if self.department_id is None or dept.id != self.department_id:
                self.parent_combo.addItem(dept.name, dept.id)
        
        # 如果是编辑模式，加载部门信息
        if self.department_id:
            pass  # 这里应该加载现有部门数据
    
    def save(self):
        """保存"""
        name = self.name_input.text().strip()
        code = self.code_input.text().strip()
        
        if not name or not code:
            QMessageBox.warning(self, '提示', '请填写部门名称和编码')
            return
        
        try:
            if self.department_id:
                # 更新
                success = self.department_service.update_department(
                    self.department_id,
                    name=name,
                    code=code,
                    parent_id=self.parent_combo.currentData(),
                    description=self.description_input.toPlainText().strip() or None
                )
            else:
                # 新建
                result = self.department_service.create_department(
                    name=name,
                    code=code,
                    parent_id=self.parent_combo.currentData(),
                    description=self.description_input.toPlainText().strip() or None
                )
                success = result is not None
            
            if success:
                self.accept()
            else:
                QMessageBox.warning(self, '警告', '保存失败')
                
        except Exception as e:
            QMessageBox.critical(self, '错误', f'保存失败: {str(e)}')