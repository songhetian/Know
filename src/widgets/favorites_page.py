"""
收藏管理页面
管理用户收藏的文档和答案
"""

import logging
from typing import Optional
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QAbstractItemView, QComboBox, QTextEdit, QGroupBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from .base_page import BasePage


class FavoritesPage(BasePage):
    """收藏管理页面"""
    
    def __init__(self, favorite_service, document_service, config: dict = None):
        super().__init__(config)
        self.favorite_service = favorite_service
        self.document_service = document_service
        self.current_favorites = []
        
        self.init_ui()
        self.apply_styles()
        self.load_favorites()
    
    def init_ui(self):
        """初始化UI界面"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 头部
        header = self.create_header('我的收藏', '管理收藏的文档和答案')
        layout.addWidget(header)
        
        # 操作区域
        button_layout = QHBoxLayout()
        
        # 分类筛选
        button_layout.addWidget(QLabel('分类:'))
        self.category_combo = QComboBox()
        self.category_combo.addItem('全部', '')
        self.category_combo.addItem('常用', '常用')
        self.category_combo.addItem('重要', '重要')
        self.category_combo.addItem('参考', '参考')
        self.category_combo.currentIndexChanged.connect(self.filter_favorites)
        button_layout.addWidget(self.category_combo)
        
        button_layout.addStretch()
        
        refresh_button = QPushButton('🔄 刷新')
        refresh_button.clicked.connect(self.load_favorites)
        button_layout.addWidget(refresh_button)
        
        layout.addLayout(button_layout)
        
        # 收藏列表
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            'ID', '文档标题', '内容片段', '备注', '分类', '操作'
        ])
        
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        
        header = self.table.horizontalHeader()
        header.setStretchLastSection(True)
        
        layout.addWidget(self.table, 1)
        
        # 统计信息
        self.stats_label = QLabel('收藏数量: 0')
        self.stats_label.setStyleSheet('color: #666; font-size: 12px;')
        layout.addWidget(self.stats_label)
        
        self.setLayout(layout)
    
    def load_favorites(self):
        """加载收藏列表"""
        try:
            if not self.current_user:
                return
            
            favorites = self.favorite_service.get_user_favorites(self.current_user.id)
            self.current_favorites = favorites
            self.display_favorites(favorites)
            
            self.stats_label.setText(f'收藏数量: {len(favorites)}')
            
        except Exception as e:
            self.logger.error(f"加载收藏列表失败: {e}")
            QMessageBox.critical(self, '错误', f'加载收藏列表失败: {str(e)}')
    
    def display_favorites(self, favorites):
        """显示收藏列表"""
        self.table.setRowCount(0)
        
        for fav in favorites:
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            # ID
            self.table.setItem(row, 0, QTableWidgetItem(str(fav.id)))
            
            # 文档标题
            title = '-'
            if fav.document:
                title = fav.document.title
            self.table.setItem(row, 1, QTableWidgetItem(title))
            
            # 内容片段
            snippet = fav.snippet or '-'
            if len(snippet) > 50:
                snippet = snippet[:50] + '...'
            self.table.setItem(row, 2, QTableWidgetItem(snippet))
            
            # 备注
            note = fav.note or '-'
            self.table.setItem(row, 3, QTableWidgetItem(note))
            
            # 分类
            self.table.setItem(row, 4, QTableWidgetItem(fav.category))
            
            # 操作
            button_widget = QWidget()
            button_layout = QHBoxLayout()
            button_layout.setContentsMargins(5, 2, 5, 2)
            
            copy_button = QPushButton('📋 复制')
            copy_button.clicked.connect(lambda checked, f=fav: self.copy_favorite(fav))
            button_layout.addWidget(copy_button)
            
            delete_button = QPushButton('🗑️ 取消收藏')
            delete_button.setStyleSheet('background-color: #ff6b6b; color: white; border: none; border-radius: 3px; padding: 3px 10px;')
            delete_button.clicked.connect(lambda checked, f=fav: self.delete_favorite(fav))
            button_layout.addWidget(delete_button)
            
            button_widget.setLayout(button_layout)
            self.table.setCellWidget(row, 5, button_widget)
    
    def filter_favorites(self):
        """筛选收藏"""
        category = self.category_combo.currentData()
        
        if not category:
            self.display_favorites(self.current_favorites)
        else:
            filtered = [f for f in self.current_favorites if f.category == category]
            self.display_favorites(filtered)
    
    def copy_favorite(self, favorite):
        """复制收藏内容"""
        try:
            content = favorite.snippet or ''
            
            if favorite.document:
                content = f"标题: {favorite.document.title}\n\n{content}"
            
            from src.utils.clipboard_utils import ClipboardUtils
            ClipboardUtils.copy_text(content)
            
        except Exception as e:
            self.logger.error(f"复制收藏失败: {e}")
    
    def delete_favorite(self, favorite):
        """删除收藏"""
        if not favorite.document:
            return
        
        reply = QMessageBox.question(
            self,
            '确认删除',
            f'确定要取消收藏 "{favorite.document.title}" 吗？',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            if self.favorite_service.remove_favorite(
                self.current_user.id,
                favorite.document_id
            ):
                QMessageBox.information(self, '成功', '已取消收藏')
                self.load_favorites()
            else:
                QMessageBox.warning(self, '警告', '取消收藏失败')
    
    def refresh(self):
        """刷新页面"""
        self.load_favorites()
