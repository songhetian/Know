"""
页面基类
定义所有页面的公共属性和方法
"""

import logging
from typing import Optional
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QFrame, QScrollArea
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont


class BasePage(QWidget):
    """页面基类"""
    
    def __init__(self, config: dict = None):
        super().__init__()
        self.config = config or {}
        self.current_user = None
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def set_current_user(self, user):
        """设置当前用户"""
        self.current_user = user
    
    def refresh(self):
        """刷新页面内容，子类可重写"""
        pass
    
    def create_header(self, title: str, subtitle: str = None) -> QWidget:
        """创建页面头部"""
        header_widget = QWidget()
        header_widget.setStyleSheet("""
            QWidget {
                background-color: white;
                border-bottom: 1px solid #ddd;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(5)
        
        title_label = QLabel(title)
        title_label.setFont(QFont('', 16, QFont.Weight.Bold))
        title_label.setStyleSheet('color: #333;')
        layout.addWidget(title_label)
        
        if subtitle:
            subtitle_label = QLabel(subtitle)
            subtitle_label.setFont(QFont('', 11))
            subtitle_label.setStyleSheet('color: #666;')
            layout.addWidget(subtitle_label)
        
        header_widget.setLayout(layout)
        return header_widget
    
    def create_separator(self) -> QFrame:
        """创建分隔线"""
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)
        separator.setStyleSheet('background-color: #ddd;')
        return separator
    
    def create_empty_state(self, message: str, icon: str = '📭') -> QWidget:
        """创建空状态提示"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        icon_label = QLabel(icon)
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setStyleSheet('font-size: 64px;')
        layout.addWidget(icon_label)
        
        message_label = QLabel(message)
        message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        message_label.setStyleSheet('color: #999; font-size: 14px;')
        layout.addWidget(message_label)
        
        widget.setLayout(layout)
        return widget
    
    def create_loading_indicator(self, message: str = '加载中...') -> QWidget:
        """创建加载指示器"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        label = QLabel(message)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet('color: #666; font-size: 14px;')
        layout.addWidget(label)
        
        widget.setLayout(layout)
        return widget