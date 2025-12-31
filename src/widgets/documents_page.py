"""
文档列表页面
文档管理和浏览页面
"""

import logging
from typing import Optional, List
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QComboBox, QListWidget, QListWidgetItem,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QAbstractItemView, QMenu, QFileDialog
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QAction
from pathlib import Path

from .base_page import BasePage


class DocumentsPage(BasePage):
    """文档列表页面"""
    
    def __init__(self, document_service, tag_service, config: dict = None):
        super().__init__(config)
        self.document_service = document_service
        self.tag_service = tag_service
        self.current_documents = []
        
        self.init_ui()
        self.apply_styles()
    
    def init_ui(self):
        """初始化UI界面"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 头部
        header = self.create_header('文档列表', '浏览和管理所有文档')
        layout.addWidget(header)
        
        # 筛选区域
        filter_widget = QWidget()
        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(10)
        
        filter_layout.addWidget(QLabel('搜索:'))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('搜索文档标题或文件名...')
        self.search_input.setMinimumWidth(200)
        filter_layout.addWidget(self.search_input)
        
        filter_layout.addWidget(QLabel('类型:'))
        self.file_type_combo = QComboBox()
        self.file_type_combo.addItem('全部', '')
        self.file_type_combo.addItem('PDF', 'pdf')
        self.file_type_combo.addItem('Word', 'docx')
        self.file_type_combo.addItem('Excel', 'xlsx')
        self.file_type_combo.addItem('PowerPoint', 'pptx')
        self.file_type_combo.addItem('文本', 'txt')
        filter_layout.addWidget(self.file_type_combo)
        
        filter_layout.addWidget(QLabel('标签:'))
        self.tag_combo = QComboBox()
        self.tag_combo.addItem('全部', '')
        filter_layout.addWidget(self.tag_combo)
        
        filter_layout.addStretch()
        
        refresh_button = QPushButton('刷新')
        refresh_button.clicked.connect(self.refresh)
        filter_layout.addWidget(refresh_button)
        
        delete_button = QPushButton('删除选中')
        delete_button.clicked.connect(self.delete_selected)
        filter_layout.addWidget(delete_button)
        
        # 添加批量删除按钮
        batch_delete_button = QPushButton('批量删除')
        batch_delete_button.setStyleSheet('background-color: #FF6B6B;')
        batch_delete_button.clicked.connect(self.batch_delete)
        filter_layout.addWidget(batch_delete_button)
        
        filter_widget.setLayout(filter_layout)
        layout.addWidget(filter_widget)
        
        # 文档表格
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            'ID', '标题', '文件名', '类型', '大小', '上传时间', '操作'
        ])
        
        # 设置表格属性
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.MultiSelection)  # 支持多选
        self.table.setAlternatingRowColors(True)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        
        # 设置列宽
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)  # ID
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # 标题
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)  # 文件名
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)  # 类型
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)  # 大小
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)  # 时间
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.ResizeToContents)  # 操作
        
        layout.addWidget(self.table, 1)
        
        # 统计信息
        self.stats_label = QLabel('共 0 个文档')
        layout.addWidget(self.stats_label)
        
        self.setLayout(layout)
        
        # 连接搜索事件
        self.search_input.textChanged.connect(self.filter_documents)
        self.file_type_combo.currentTextChanged.connect(self.filter_documents)
        self.tag_combo.currentTextChanged.connect(self.filter_documents)
        
        # 加载数据
        self.load_documents()
        self.load_tags()
    
    def load_documents(self):
        """加载文档列表"""
        try:
            user_id = self.current_user.id if self.current_user else None
            documents = self.document_service.get_documents(user_id=user_id, limit=1000)
            self.current_documents = documents
            self.display_documents(documents)
        except Exception as e:
            self.logger.error(f"加载文档列表失败: {e}")
            QMessageBox.critical(self, '错误', f'加载文档列表失败: {str(e)}')
    
    def load_tags(self):
        """加载标签列表"""
        try:
            tags = self.tag_service.get_all_tags()
            self.tag_combo.clear()
            self.tag_combo.addItem('全部', '')
            for tag in tags:
                self.tag_combo.addItem(tag.name, tag.name)
        except Exception as e:
            self.logger.error(f"加载标签失败: {e}")
    
    def display_documents(self, documents: List):
        """显示文档列表"""
        self.table.setRowCount(0)
        
        for doc in documents:
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            # ID
            self.table.setItem(row, 0, QTableWidgetItem(str(doc.id)))
            
            # 标题
            self.table.setItem(row, 1, QTableWidgetItem(doc.title))
            
            # 文件名
            self.table.setItem(row, 2, QTableWidgetItem(doc.filename))
            
            # 类型
            self.table.setItem(row, 3, QTableWidgetItem(doc.file_type.upper()))
            
            # 大小
            size_text = self.format_file_size(doc.file_size)
            self.table.setItem(row, 4, QTableWidgetItem(size_text))
            
            # 上传时间
            time_text = doc.upload_time.strftime('%Y-%m-%d %H:%M') if doc.upload_time else ''
            self.table.setItem(row, 5, QTableWidgetItem(time_text))
            
            # 操作按钮
            button_widget = QWidget()
            button_layout = QHBoxLayout()
            button_layout.setContentsMargins(2, 2, 2, 2)
            button_layout.setSpacing(5)
            
            view_button = QPushButton('查看')
            view_button.clicked.connect(lambda checked, d=doc: self.view_document(d))
            button_layout.addWidget(view_button)
            
            edit_button = QPushButton('编辑')
            edit_button.clicked.connect(lambda checked, d=doc: self.edit_document(d))
            button_layout.addWidget(edit_button)
            
            download_button = QPushButton('下载')
            download_button.clicked.connect(lambda checked, d=doc: self.download_document(d))
            button_layout.addWidget(download_button)
            
            button_widget.setLayout(button_layout)
            self.table.setCellWidget(row, 6, button_widget)
        
        self.stats_label.setText(f'共 {len(documents)} 个文档')
    
    def filter_documents(self):
        """筛选文档"""
        search_text = self.search_input.text().lower()
        file_type = self.file_type_combo.currentData()
        tag = self.tag_combo.currentData()
        
        filtered = []
        for doc in self.current_documents:
            # 搜索筛选
            if search_text:
                if (search_text not in doc.title.lower() and 
                    search_text not in doc.filename.lower()):
                    continue
            
            # 文件类型筛选
            if file_type and doc.file_type != file_type:
                continue
            
            # 标签筛选
            if tag:
                doc_tags = [t.tag.name for t in doc.tags]
                if tag not in doc_tags:
                    continue
            
            filtered.append(doc)
        
        self.display_documents(filtered)
    
    def view_document(self, doc):
        """查看文档"""
        try:
            content = self.document_service.get_document_content(doc.id)
            
            # 使用文档查看器
            from .document_viewer import DocumentViewer
            viewer = DocumentViewer(doc, content, self)
            viewer.exec()
            
        except Exception as e:
            self.logger.error(f"查看文档失败: {e}")
            QMessageBox.critical(self, '错误', f'查看文档失败: {str(e)}')
    
    def edit_document(self, doc):
        """编辑文档"""
        QMessageBox.information(self, '提示', '编辑功能开发中...')
    
    def download_document(self, doc):
        """下载文档"""
        try:
            default_path = Path(doc.filename).name
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                '保存文件',
                default_path,
                f'{doc.file_type} files (*.{doc.file_type})'
            )
            
            if file_path:
                from src.utils.file_utils import FileUtils
                FileUtils.copy_file(doc.file_path, file_path)
                self.document_service.increment_download_count(doc.id)
                QMessageBox.information(self, '成功', '文件下载成功')
        except Exception as e:
            self.logger.error(f"下载文档失败: {e}")
            QMessageBox.critical(self, '错误', f'下载文档失败: {str(e)}')
    
    def delete_selected(self):
        """删除选中的文档"""
        selected_rows = self.table.selectionModel().selectedRows()
        if len(selected_rows) == 0:
            QMessageBox.warning(self, '提示', '请先选择要删除的文档')
            return
        
        if len(selected_rows) > 1:
            reply = QMessageBox.question(
                self,
                '确认删除',
                f'确定要删除选中的 {len(selected_rows)} 个文档吗？',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
        else:
            row = selected_rows[0].row()
            doc_title = self.table.item(row, 1).text()
            reply = QMessageBox.question(
                self,
                '确认删除',
                f'确定要删除文档 "{doc_title}" 吗？',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
        
        if reply == QMessageBox.StandardButton.Yes:
            user_id = self.current_user.id if self.current_user else 1
            success_count = 0
            
            for selected_row in selected_rows:
                row = selected_row.row()
                doc_id = int(self.table.item(row, 0).text())
                try:
                    if self.document_service.delete_document(doc_id, user_id):
                        success_count += 1
                except Exception as e:
                    self.logger.error(f"删除文档失败: {e}")
            
            if success_count > 0:
                self.load_documents()
                QMessageBox.information(self, '成功', f'成功删除 {success_count}/{len(selected_rows)} 个文档')
            else:
                QMessageBox.warning(self, '失败', '删除文档失败')
    
    def batch_delete(self):
        """批量删除文档"""
        selected_rows = self.table.selectionModel().selectedRows()
        if len(selected_rows) == 0:
            QMessageBox.warning(self, '提示', '请先选择要删除的文档')
            return
        
        reply = QMessageBox.question(
            self,
            '批量删除确认',
            f'确定要批量删除选中的 {len(selected_rows)} 个文档吗？\n此操作不可撤销！',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            user_id = self.current_user.id if self.current_user else 1
            success_count = 0
            failed_count = 0
            
            for selected_row in selected_rows:
                row = selected_row.row()
                doc_id = int(self.table.item(row, 0).text())
                try:
                    if self.document_service.delete_document(doc_id, user_id):
                        success_count += 1
                    else:
                        failed_count += 1
                except Exception as e:
                    self.logger.error(f"删除文档失败: {e}")
                    failed_count += 1
            
            self.load_documents()
            
            if failed_count == 0:
                QMessageBox.information(self, '成功', f'成功删除 {success_count} 个文档')
            else:
                QMessageBox.warning(
                    self, 
                    '部分成功', 
                    f'成功删除 {success_count} 个文档，失败 {failed_count} 个'
                )
    
    def format_file_size(self, size_bytes: int) -> str:
        """格式化文件大小"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"
    
    def refresh(self):
        """刷新页面"""
        self.load_documents()
        self.load_tags()
    
    def apply_styles(self):
        """应用样式"""
        self.setStyleSheet("""
            QLineEdit, QComboBox {
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 5px 10px;
                background-color: white;
                font-size: 12px;
            }
            
            QPushButton {
                background-color: #007ACC;
                color: white;
                border: none;
                border-radius: 3px;
                padding: 5px 12px;
                font-size: 11px;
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