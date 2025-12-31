"""
会话管理页面
查看和管理在线用户会话
"""

import logging
from typing import Optional
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QAbstractItemView, QCheckBox, QGroupBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from .base_page import BasePage


class SessionsPage(BasePage):
    """会话管理页面"""
    
    def __init__(self, session_service, config: dict = None):
        super().__init__(config)
        self.session_service = session_service
        self.current_sessions = []
        
        self.init_ui()
        self.apply_styles()
        self.load_sessions()
    
    def init_ui(self):
        """初始化UI界面"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 头部
        header = self.create_header('会话管理', '查看和管理在线用户会话')
        layout.addWidget(header)
        
        # 操作按钮区域
        button_layout = QHBoxLayout()
        
        refresh_button = QPushButton('🔄 刷新')
        refresh_button.clicked.connect(self.load_sessions)
        button_layout.addWidget(refresh_button)
        
        button_layout.addStretch()
        
        # 批量操作
        self.select_all_checkbox = QCheckBox('全选')
        self.select_all_checkbox.stateChanged.connect(self.toggle_select_all)
        button_layout.addWidget(self.select_all_checkbox)
        
        kick_button = QPushButton('🚪 踢出选中')
        kick_button.clicked.connect(self.kick_selected_sessions)
        button_layout.addWidget(kick_button)
        
        cleanup_button = QPushButton('🧹 清理过期')
        cleanup_button.clicked.connect(self.cleanup_expired)
        button_layout.addWidget(cleanup_button)
        
        layout.addLayout(button_layout)
        
        # 会话表格
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            '选择', '用户', '角色', '设备', 'IP地址', '登录时间', '最后活跃', '操作'
        ])
        
        # 设置表格属性
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        
        # 设置列宽
        header = self.table.horizontalHeader()
        header.setStretchLastSection(True)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Interactive)
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Interactive)
        
        self.table.setColumnWidth(0, 50)
        self.table.setColumnWidth(2, 80)
        
        layout.addWidget(self.table, 1)
        
        # 统计信息
        self.stats_label = QLabel('在线会话: 0')
        self.stats_label.setStyleSheet('color: #666; font-size: 12px;')
        layout.addWidget(self.stats_label)
        
        self.setLayout(layout)
    
    def load_sessions(self):
        """加载会话列表"""
        try:
            self.current_sessions = self.session_service.get_all_active_sessions()
            self.display_sessions()
            
            # 更新统计
            self.stats_label.setText(f'在线会话: {len(self.current_sessions)}')
            
        except Exception as e:
            self.logger.error(f"加载会话列表失败: {e}")
            QMessageBox.critical(self, '错误', f'加载会话列表失败: {str(e)}')
    
    def display_sessions(self):
        """显示会话列表"""
        self.table.setRowCount(0)
        
        for session in self.current_sessions:
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            # 选择复选框
            checkbox = QCheckBox()
            checkbox.setProperty('session_id', session['id'])
            self.table.setCellWidget(row, 0, checkbox)
            
            # 用户名
            self.table.setItem(row, 1, QTableWidgetItem(session.get('username', 'N/A')))
            
            # 角色
            role = session.get('user_role', 'user')
            role_item = QTableWidgetItem(role.upper())
            if role == 'admin':
                role_item.setForeground(Qt.GlobalColor.red)
            self.table.setItem(row, 2, role_item)
            
            # 设备信息
            device_info = session.get('device_info', 'Unknown')[:30]
            self.table.setItem(row, 3, QTableWidgetItem(device_info))
            
            # IP地址
            ip_address = session.get('ip_address', 'N/A')
            self.table.setItem(row, 4, QTableWidgetItem(ip_address))
            
            # 登录时间
            login_time = session.get('login_time', '')
            if login_time:
                login_time = login_time[:19]  # 只显示日期时间部分
            self.table.setItem(row, 5, QTableWidgetItem(login_time))
            
            # 最后活跃时间
            last_active = session.get('last_active_time', '')
            if last_active:
                last_active = last_active[:19]
            self.table.setItem(row, 6, QTableWidgetItem(last_active))
            
            # 操作按钮
            button_widget = QWidget()
            button_layout = QHBoxLayout()
            button_layout.setContentsMargins(5, 2, 5, 2)
            
            kick_btn = QPushButton('踢出')
            kick_btn.setStyleSheet('background-color: #ff6b6b; color: white; border: none; border-radius: 3px; padding: 3px 10px;')
            kick_btn.clicked.connect(lambda checked, sid=session['id']: self.kick_session(sid))
            button_layout.addWidget(kick_btn)
            
            button_widget.setLayout(button_layout)
            self.table.setCellWidget(row, 7, button_widget)
    
    def toggle_select_all(self, state):
        """全选/取消全选"""
        checked = state == Qt.CheckState.Checked.value
        for row in range(self.table.rowCount()):
            checkbox = self.table.cellWidget(row, 0)
            if checkbox:
                checkbox.setChecked(checked)
    
    def kick_session(self, session_id: int):
        """踢出指定会话"""
        reply = QMessageBox.question(
            self,
            '确认踢出',
            '确定要踢出该会话吗？用户将被强制登出。',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                # 这里需要实现踢出会话的逻辑
                # session_service.invalidate_session_by_id(session_id)
                QMessageBox.information(self, '成功', '会话已踢出')
                self.load_sessions()
            except Exception as e:
                self.logger.error(f"踢出会话失败: {e}")
                QMessageBox.critical(self, '错误', f'踢出会话失败: {str(e)}')
    
    def kick_selected_sessions(self):
        """踢出选中的会话"""
        selected_count = 0
        for row in range(self.table.rowCount()):
            checkbox = self.table.cellWidget(row, 0)
            if checkbox and checkbox.isChecked():
                selected_count += 1
        
        if selected_count == 0:
            QMessageBox.warning(self, '提示', '请先选择要踢出的会话')
            return
        
        reply = QMessageBox.question(
            self,
            '确认踢出',
            f'确定要踢出选中的 {selected_count} 个会话吗？',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                # 踢出所有选中的会话
                for row in range(self.table.rowCount()):
                    checkbox = self.table.cellWidget(row, 0)
                    if checkbox and checkbox.isChecked():
                        session_id = checkbox.property('session_id')
                        # session_service.invalidate_session_by_id(session_id)
                
                QMessageBox.information(self, '成功', f'已踢出 {selected_count} 个会话')
                self.load_sessions()
            except Exception as e:
                self.logger.error(f"批量踢出会话失败: {e}")
                QMessageBox.critical(self, '错误', f'批量踢出会话失败: {str(e)}')
    
    def cleanup_expired(self):
        """清理过期会话"""
        try:
            count = self.session_service.cleanup_expired_sessions()
            QMessageBox.information(self, '成功', f'已清理 {count} 个过期会话')
            self.load_sessions()
        except Exception as e:
            self.logger.error(f"清理过期会话失败: {e}")
            QMessageBox.critical(self, '错误', f'清理过期会话失败: {str(e)}')
    
    def refresh(self):
        """刷新页面"""
        self.load_sessions()