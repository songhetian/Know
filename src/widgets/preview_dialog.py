"""
文档预览对话框
在线预览文档内容
"""

import logging
from typing import Optional
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTextEdit, QTabWidget, QWidget, QMessageBox, QScrollArea
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QTextDocument


class DocumentPreviewDialog(QDialog):
    """文档预览对话框"""
    
    def __init__(self, document, document_content, parent=None):
        super().__init__(parent)
        self.document = document
        self.document_content = document_content
        
        self.init_ui()
        self.apply_styles()
    
    def init_ui(self):
        """初始化UI界面"""
        self.setWindowTitle(f'预览 - {self.document.title}')
        self.setMinimumSize(800, 600)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        # 文档信息
        info_widget = QWidget()
        info_layout = QVBoxLayout()
        info_layout.setSpacing(5)
        
        title_label = QLabel(self.document.title)
        title_label.setFont(QFont('', 16, QFont.Weight.Bold))
        info_layout.addWidget(title_label)
        
        info_text = f"文件名: {self.document.filename} | 类型: {self.document.file_type.upper()} | 大小: {self.format_file_size(self.document.file_size)}"
        info_label = QLabel(info_text)
        info_label.setStyleSheet('color: #666; font-size: 12px;')
        info_layout.addWidget(info_label)
        
        if self.document.description:
            desc_label = QLabel(f"描述: {self.document.description}")
            desc_label.setStyleSheet('color: #888; font-size: 11px;')
            desc_label.setWordWrap(True)
            info_layout.addWidget(desc_label)
        
        info_widget.setLayout(info_layout)
        layout.addWidget(info_widget)
        
        # 分隔线
        from PyQt6.QtWidgets import QFrame
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(separator)
        
        # 内容预览
        self.tab_widget = QTabWidget()
        
        # 纯文本预览
        text_tab = QWidget()
        text_layout = QVBoxLayout()
        
        self.text_preview = QTextEdit()
        self.text_preview.setReadOnly(True)
        self.text_preview.setLineWrapMode(QTextEdit.LineWrapMode.WidgetWidth)
        
        if self.document_content:
            self.text_preview.setPlainText(self.document_content.content_text)
        else:
            self.text_preview.setPlainText('无内容')
        
        text_layout.addWidget(self.text_preview)
        text_tab.setLayout(text_layout)
        self.tab_widget.addTab(text_tab, '纯文本')
        
        # 格式化预览（简化版）
        format_tab = QWidget()
        format_layout = QVBoxLayout()
        
        self.format_preview = QTextEdit()
        self.format_preview.setReadOnly(True)
        self.format_preview.setLineWrapMode(QTextEdit.LineWrapMode.WidgetWidth)
        
        if self.document_content:
            # 简单的格式化处理
            formatted_text = self.format_content(self.document_content.content_text)
            self.format_preview.setHtml(formatted_text)
        else:
            self.format_preview.setHtml('<p>无内容</p>')
        
        format_layout.addWidget(self.format_preview)
        format_tab.setLayout(format_layout)
        self.tab_widget.addTab(format_tab, '格式化')
        
        layout.addWidget(self.tab_widget, 1)
        
        # 操作按钮
        button_layout = QHBoxLayout()
        
        close_button = QPushButton('关闭')
        close_button.clicked.connect(self.accept)
        button_layout.addWidget(close_button)
        
        button_layout.addStretch()
        
        download_button = QPushButton('下载文档')
        download_button.clicked.connect(self.download_document)
        button_layout.addWidget(download_button)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def format_content(self, text: str) -> str:
        """
        格式化内容为HTML
        
        Args:
            text: 原始文本
            
        Returns:
            HTML格式的内容
        """
        # 简单的格式化处理
        html = '<div style="font-family: Microsoft YaHei, sans-serif; line-height: 1.6;">'
        
        # 按段落分割
        paragraphs = text.split('\n\n')
        
        for para in paragraphs:
            if para.strip():
                # 检测是否是标题
                if para.strip().startswith('#'):
                    level = min(len(para.strip().split()[0]), 6)
                    title = para.strip().lstrip('#').strip()
                    html += f'<h{level}>{title}</h{level}>'
                else:
                    html += f'<p>{para.strip()}</p>'
        
        html += '</div>'
        return html
    
    def download_document(self):
        """下载文档"""
        try:
            from pathlib import Path
            from PyQt6.QtWidgets import QFileDialog
            from src.utils.file_utils import FileUtils
            
            default_path = Path(self.document.filename).name
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                '保存文件',
                default_path,
                f'{self.document.file_type} files (*.{self.document.file_type})'
            )
            
            if file_path:
                FileUtils.copy_file(self.document.file_path, file_path)
                QMessageBox.information(self, '成功', '文件下载成功')
        except Exception as e:
            logging.getLogger(__name__).error(f"下载文档失败: {e}")
            QMessageBox.critical(self, '错误', f'下载文档失败: {str(e)}')
    
    def format_file_size(self, size_bytes: int) -> str:
        """格式化文件大小"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"
    
    def apply_styles(self):
        """应用样式"""
        self.setStyleSheet("""
            QDialog {
                background-color: #f5f5f5;
                font-family: Microsoft YaHei, sans-serif;
            }
            
            QTextEdit {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 10px;
                font-size: 13px;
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