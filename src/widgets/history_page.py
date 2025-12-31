"""
搜索历史页面
查看和管理搜索历史
"""

import logging
from typing import Optional, List
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QAbstractItemView, QMenu
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from datetime import datetime

from .base_page import BasePage


class HistoryPage(BasePage):
    """搜索历史页面"""
    
    def __init__(self, search_service, config: dict = None):
        super().__init__(config)
        self.search_service = search_service
        self.current_history = []
        
        self.init_ui()
        self.apply_styles()
    
    def init_ui(self):
        """初始化UI界面"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 头部
        header = self.create_header('搜索历史', '查看您的搜索记录')
        layout.addWidget(header)
        
        # 操作按钮
        button_layout = QHBoxLayout()
        
        # 搜索框
        button_layout.addWidget(QLabel('搜索:'))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('搜索历史记录...')
        self.search_input.textChanged.connect(self.filter_history)
        button_layout.addWidget(self.search_input)
        
        refresh_button = QPushButton('🔄 刷新')
        refresh_button.clicked.connect(self.refresh)
        button_layout.addWidget(refresh_button)
        
        button_layout.addStretch()
        
        clear_button = QPushButton('🗑️ 清空历史')
        clear_button.clicked.connect(self.clear_history)
        button_layout.addWidget(clear_button)
        
        layout.addLayout(button_layout)
        
        # 历史记录表格
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            '序号', '搜索关键词', '结果数', '执行时间', '搜索时间'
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
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        
        layout.addWidget(self.table, 1)
        
        # 统计信息
        self.stats_label = QLabel('共 0 条搜索记录')
        layout.addWidget(self.stats_label)
        
        self.setLayout(layout)
        
        # 加载数据
        self.load_history()
    
    def load_history(self):
        """加载搜索历史"""
        if not self.current_user:
            self.stats_label.setText('请先登录')
            return
        
        try:
            history = self.search_service.get_search_history(self.current_user.id, limit=100)
            self.current_history = history
            self.display_history(history)
        except Exception as e:
            self.logger.error(f"加载搜索历史失败: {e}")
            QMessageBox.critical(self, '错误', f'加载搜索历史失败: {str(e)}')
    
    def display_history(self, history: List):
        """显示搜索历史"""
        self.table.setRowCount(0)
        
        for i, record in enumerate(history, 1):
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            # 序号
            self.table.setItem(row, 0, QTableWidgetItem(str(i)))
            
            # 搜索关键词
            self.table.setItem(row, 1, QTableWidgetItem(record.query_text))
            
            # 结果数
            self.table.setItem(row, 2, QTableWidgetItem(str(record.results_count)))
            
            # 执行时间
            exec_time = f"{record.execution_time:.2f} ms" if record.execution_time else 'N/A'
            self.table.setItem(row, 3, QTableWidgetItem(exec_time))
            
            # 搜索时间
            time_text = record.search_time.strftime('%Y-%m-%d %H:%M:%S') if record.search_time else ''
            self.table.setItem(row, 4, QTableWidgetItem(time_text))
        
        self.stats_label.setText(f'共 {len(history)} 条搜索记录')
    
    def filter_history(self):
        """筛选历史记录"""
        search_text = self.search_input.text().strip().lower()
        
        if not search_text:
            self.display_history(self.current_history)
            return
        
        filtered = []
        for record in self.current_history:
            if search_text in record.query_text.lower():
                filtered.append(record)
        
        self.display_history(filtered)
    
    def clear_history(self):
        """清空搜索历史"""
        if not self.current_user:
            return
        
        reply = QMessageBox.question(
            self,
            '确认清空',
            '确定要清空所有搜索历史吗？',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                success = self.search_service.clear_search_history(self.current_user.id)
                if success:
                    self.load_history()
                    QMessageBox.information(self, '成功', '搜索历史已清空')
                else:
                    QMessageBox.warning(self, '失败', '清空搜索历史失败')
            except Exception as e:
                self.logger.error(f"清空搜索历史失败: {e}")
                QMessageBox.critical(self, '错误', f'清空搜索历史失败: {str(e)}')
    
    def refresh(self):
        """刷新页面"""
        self.load_history()
    
    def apply_styles(self):
        """应用样式"""
        self.setStyleSheet("""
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