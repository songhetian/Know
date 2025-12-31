"""
系统设置页面
应用程序配置和设置
"""

import logging
from typing import Optional
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QComboBox, QSpinBox, QCheckBox, QGroupBox,
    QFormLayout, QMessageBox, QFileDialog, QTabWidget
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from .base_page import BasePage


class SettingsPage(BasePage):
    """系统设置页面"""
    
    def __init__(self, config: dict = None):
        super().__init__(config)
        self.config = config or {}
        
        self.init_ui()
        self.apply_styles()
    
    def init_ui(self):
        """初始化UI界面"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 头部
        header = self.create_header('系统设置', '配置应用程序参数')
        layout.addWidget(header)
        
        # 创建标签页
        tabs = QTabWidget()
        
        # 搜索设置
        search_tab = self.create_search_settings()
        tabs.addTab(search_tab, '搜索设置')
        
        # 存储设置
        storage_tab = self.create_storage_settings()
        tabs.addTab(storage_tab, '存储设置')
        
        # 关于
        about_tab = self.create_about_tab()
        tabs.addTab(about_tab, '关于')
        
        layout.addWidget(tabs, 1)
        
        # 保存按钮
        save_button = QPushButton('保存设置')
        save_button.setMinimumHeight(40)
        save_button.clicked.connect(self.save_settings)
        layout.addWidget(save_button)
        
        self.setLayout(layout)
    
    def create_search_settings(self) -> QWidget:
        """创建搜索设置页面"""
        widget = QWidget()
        layout = QFormLayout()
        layout.setSpacing(15)
        
        # 每页结果数
        self.results_per_page = QSpinBox()
        self.results_per_page.setRange(5, 100)
        self.results_per_page.setValue(self.config.get('results_per_page', 20))
        layout.addRow('每页结果数:', self.results_per_page)
        
        # 摘要长度
        self.snippet_length = QSpinBox()
        self.snippet_length.setRange(50, 500)
        self.snippet_length.setValue(self.config.get('highlight_snippet_length', 200))
        layout.addRow('摘要长度:', self.snippet_length)
        
        # 启用搜索历史
        self.enable_history = QCheckBox()
        self.enable_history.setChecked(self.config.get('enable_search_history', True))
        layout.addRow('启用搜索历史:', self.enable_history)
        
        # 搜索超时
        self.search_timeout = QSpinBox()
        self.search_timeout.setRange(5, 120)
        self.search_timeout.setValue(self.config.get('search_timeout', 30))
        self.search_timeout.setSuffix(' 秒')
        layout.addRow('搜索超时:', self.search_timeout)
        
        widget.setLayout(layout)
        return widget
    
    def create_storage_settings(self) -> QWidget:
        """创建存储设置页面"""
        widget = QWidget()
        layout = QFormLayout()
        layout.setSpacing(15)
        
        # 本地存储路径
        self.storage_path = QLineEdit()
        self.storage_path.setText(self.config.get('local_path', './uploads'))
        self.storage_path.setReadOnly(True)
        
        path_layout = QHBoxLayout()
        path_layout.addWidget(self.storage_path)
        
        browse_button = QPushButton('浏览...')
        browse_button.clicked.connect(self.browse_storage_path)
        path_layout.addWidget(browse_button)
        
        layout.addRow('本地存储路径:', path_layout)
        
        # 最大文件大小
        self.max_file_size = QSpinBox()
        self.max_file_size.setRange(1, 500)
        self.max_file_size.setValue(self.config.get('max_file_size', 50))
        self.max_file_size.setSuffix(' MB')
        layout.addRow('最大文件大小:', self.max_file_size)
        
        # 启用网络存储
        self.enable_network = QCheckBox()
        self.enable_network.setChecked(self.config.get('enable_network_storage', False))
        layout.addRow('启用网络存储:', self.enable_network)
        
        # 网络存储路径
        self.network_path = QLineEdit()
        self.network_path.setText(self.config.get('network_path', ''))
        layout.addRow('网络存储路径:', self.network_path)
        
        # 支持的文件类型
        self.file_types = QLineEdit()
        self.file_types.setText(', '.join(self.config.get('allowed_extensions', [])))
        layout.addRow('支持的文件类型:', self.file_types)
        
        widget.setLayout(layout)
        return widget
    
    def create_about_tab(self) -> QWidget:
        """创建关于页面"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(20)
        
        # 标题
        title_label = QLabel('知识库搜索系统')
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setFont(QFont('', 20, QFont.Weight.Bold))
        layout.addWidget(title_label)
        
        # 版本
        version_label = QLabel('版本 1.0.0')
        version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version_label.setStyleSheet('color: #666; font-size: 14px;')
        layout.addWidget(version_label)
        
        # 描述
        desc_label = QLabel(
            '一个功能完整的本地知识库搜索系统，\n'
            '支持多种文档格式的上传和全文搜索。'
        )
        desc_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc_label.setStyleSheet('color: #333; font-size: 12px;')
        layout.addWidget(desc_label)
        
        # 技术栈
        tech_label = QLabel(
            '技术栈:\n'
            '• PySide6 (GUI)\n'
            '• SQLAlchemy (ORM)\n'
            '• MySQL (数据库)\n'
            '• pdfplumber, python-docx (文档解析)'
        )
        tech_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tech_label.setStyleSheet('color: #666; font-size: 11px;')
        layout.addWidget(tech_label)
        
        layout.addStretch()
        
        widget.setLayout(layout)
        return widget
    
    def browse_storage_path(self):
        """浏览存储路径"""
        path = QFileDialog.getExistingDirectory(
            self,
            '选择存储目录',
            self.storage_path.text()
        )
        
        if path:
            self.storage_path.setText(path)
    
    def save_settings(self):
        """保存设置"""
        try:
            # 更新配置
            self.config['results_per_page'] = self.results_per_page.value()
            self.config['highlight_snippet_length'] = self.snippet_length.value()
            self.config['enable_search_history'] = self.enable_history.isChecked()
            self.config['search_timeout'] = self.search_timeout.value()
            self.config['local_path'] = self.storage_path.text()
            self.config['max_file_size'] = self.max_file_size.value() * 1024 * 1024  # 转换为字节
            self.config['enable_network_storage'] = self.enable_network.isChecked()
            self.config['network_path'] = self.network_path.text()
            self.config['allowed_extensions'] = [
                ext.strip() for ext in self.file_types.text().split(',')
            ]
            
            QMessageBox.information(self, '成功', '设置已保存')
            
        except Exception as e:
            self.logger.error(f"保存设置失败: {e}")
            QMessageBox.critical(self, '错误', f'保存设置失败: {str(e)}')
    
    def apply_styles(self):
        """应用样式"""
        self.setStyleSheet("""
            QLineEdit, QSpinBox, QComboBox {
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 8px 12px;
                background-color: white;
                font-size: 13px;
            }
            
            QLineEdit:focus, QSpinBox:focus {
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
            
            QTabWidget::pane {
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: white;
            }
            
            QTabBar::tab {
                background-color: #f5f5f5;
                padding: 8px 16px;
                border: 1px solid #ddd;
                border-bottom: none;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
            }
            
            QTabBar::tab:selected {
                background-color: white;
                border-bottom: 1px solid white;
            }
        """)
