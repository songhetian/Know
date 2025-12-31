"""
上传页面
文档上传功能页面
"""

import logging
import os
from typing import Optional, List
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QTextEdit, QComboBox, QListWidget, QListWidgetItem,
    QFileDialog, QProgressBar, QMessageBox, QFrame, QScrollArea,
    QSplitter, QGridLayout
)
from PyQt6.QtCore import Qt, pyqtSignal, QThread
from PyQt6.QtGui import QFont, QDragEnterEvent, QDropEvent
from pathlib import Path

from .base_page import BasePage


class UploadPage(BasePage):
    """上传页面"""
    
    def __init__(self, document_service, tag_service, config: dict = None):
        super().__init__(config)
        self.document_service = document_service
        self.tag_service = tag_service
        self.selected_files = []
        self.uploading = False
        
        self.init_ui()
        self.apply_styles()
        self.load_tags()
    
    def init_ui(self):
        """初始化UI界面"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 头部
        header = self.create_header('上传文档', '支持PDF、Word、Excel、PowerPoint、TXT等格式')
        layout.addWidget(header)
        
        # 分割器：左侧文件选择，右侧文档信息
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 左侧：文件选择区域
        left_widget = QWidget()
        left_layout = QVBoxLayout()
        left_layout.setSpacing(10)
        
        # 拖放上传区域
        self.drop_zone = DropZone(self.config)
        self.drop_zone.files_dropped.connect(self.on_files_dropped)
        left_layout.addWidget(self.drop_zone, 1)
        
        # 选择文件按钮
        select_button = QPushButton('选择文件')
        select_button.clicked.connect(self.select_files)
        left_layout.addWidget(select_button)
        
        # 已选文件列表
        left_layout.addWidget(QLabel('已选文件:'))
        
        file_list_layout = QVBoxLayout()
        self.file_list = QListWidget()
        file_list_layout.addWidget(self.file_list, 1)
        
        # 文件操作按钮
        file_button_layout = QHBoxLayout()
        
        remove_button = QPushButton('移除选中')
        remove_button.clicked.connect(self.remove_selected_files)
        file_button_layout.addWidget(remove_button)
        
        clear_button = QPushButton('清空全部')
        clear_button.clicked.connect(self.clear_selection)
        file_button_layout.addWidget(clear_button)
        
        file_list_layout.addLayout(file_button_layout)
        left_layout.addLayout(file_list_layout, 1)
        
        left_widget.setLayout(left_layout)
        splitter.addWidget(left_widget)
        
        # 右侧：文档信息编辑
        right_widget = QWidget()
        right_layout = QVBoxLayout()
        right_layout.setSpacing(10)
        
        # 文档标题
        right_layout.addWidget(QLabel('文档标题:'))
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText('自动从文件名提取')
        right_layout.addWidget(self.title_input)
        
        # 部门选择
        right_layout.addWidget(QLabel('所属部门:'))
        self.department_combo = QComboBox()
        self.department_combo.addItem('公开文档', None)
        right_layout.addWidget(self.department_combo)
        
        # 文档描述
        right_layout.addWidget(QLabel('文档描述:'))
        self.description_input = QTextEdit()
        self.description_input.setMaximumHeight(100)
        self.description_input.setPlaceholderText('可选，添加文档描述...')
        right_layout.addWidget(self.description_input)
        
        # 标签选择
        right_layout.addWidget(QLabel('选择标签:'))
        self.tag_list = QListWidget()
        self.tag_list.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        right_layout.addWidget(self.tag_list, 1)
        
        # 添加新标签
        tag_layout = QHBoxLayout()
        self.new_tag_input = QLineEdit()
        self.new_tag_input.setPlaceholderText('输入新标签名称')
        tag_layout.addWidget(self.new_tag_input)
        
        add_tag_button = QPushButton('添加')
        add_tag_button.clicked.connect(self.add_new_tag)
        tag_layout.addWidget(add_tag_button)
        
        right_layout.addLayout(tag_layout)
        
        # 上传按钮
        self.upload_button = QPushButton('开始上传')
        self.upload_button.setMinimumHeight(40)
        self.upload_button.clicked.connect(self.start_upload)
        right_layout.addWidget(self.upload_button)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        right_layout.addWidget(self.progress_bar)
        
        right_widget.setLayout(right_layout)
        splitter.addWidget(right_widget)
        
        # 设置分割器比例
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 1)
        
        layout.addWidget(splitter, 1)
        self.setLayout(layout)
    
    def load_tags(self):
        """加载标签列表"""
        try:
            tags = self.tag_service.get_all_tags()
            self.tag_list.clear()
            for tag in tags:
                item = QListWidgetItem(tag.name)
                item.setData(Qt.ItemDataRole.UserRole, tag.name)
                item.setForeground(Qt.GlobalColor.white)
                item.setBackground(Qt.GlobalColor.gray)
                self.tag_list.addItem(item)
        except Exception as e:
            self.logger.error(f"加载标签失败: {e}")
    
    def load_departments(self):
        """加载部门列表"""
        try:
            if hasattr(self.document_service, 'department_service') and self.document_service.department_service:
                departments = self.document_service.department_service.get_all_departments()
                self.department_combo.clear()
                self.department_combo.addItem('公开文档', None)
                for dept in departments:
                    self.department_combo.addItem(dept.name, dept.id)
        except Exception as e:
            self.logger.error(f"加载部门列表失败: {e}")
    
    def select_files(self):
        """选择文件"""
        file_types = [
            '支持的文件 (*.pdf *.doc *.docx *.txt *.ppt *.pptx *.xls *.xlsx)',
            'PDF文件 (*.pdf)',
            'Word文件 (*.doc *.docx)',
            'Excel文件 (*.xls *.xlsx)',
            'PowerPoint文件 (*.ppt *.pptx)',
            '文本文件 (*.txt)',
            '所有文件 (*.*)'
        ]
        
        files, _ = QFileDialog.getOpenFileNames(
            self,
            '选择文件',
            '',
            ';;'.join(file_types)
        )
        
        if files:
            self.on_files_dropped(files)
    
    def on_files_dropped(self, files: List[str]):
        """处理拖放或选择的文件"""
        added_count = 0
        for file_path in files:
            if file_path not in self.selected_files:
                # 检查文件类型是否支持
                if self.is_file_supported(file_path):
                    self.selected_files.append(file_path)
                    item = QListWidgetItem(Path(file_path).name)
                    item.setData(Qt.ItemDataRole.UserRole, file_path)
                    self.file_list.addItem(item)
                    added_count += 1
                else:
                    # 显示不支持文件类型的提示
                    self.logger.warning(f"不支持的文件类型: {file_path}")
        
        # 更新标题
        if added_count > 0:
            self.update_title_from_first_file()
            
            # 显示提示
            from .toast import Toast
            Toast.show(self, f"成功添加 {added_count} 个文件", Toast.SUCCESS)
    
    def is_file_supported(self, file_path: str) -> bool:
        """检查文件是否支持"""
        supported_extensions = ['.pdf', '.doc', '.docx', '.txt', '.ppt', '.pptx', '.xls', '.xlsx']
        return Path(file_path).suffix.lower() in supported_extensions
    
    def update_title_from_first_file(self):
        """从第一个文件更新标题"""
        if len(self.selected_files) == 1:
            filename = Path(self.selected_files[0]).stem
            self.title_input.setText(filename)
        elif len(self.selected_files) > 1:
            self.title_input.setText(f"批量上传 ({len(self.selected_files)} 个文件)")
    
    def remove_selected_files(self):
        """移除选中的文件"""
        selected_items = self.file_list.selectedItems()
        for item in selected_items:
            file_path = item.data(Qt.ItemDataRole.UserRole)
            if file_path in self.selected_files:
                self.selected_files.remove(file_path)
            self.file_list.takeItem(self.file_list.row(item))
        
        # 更新标题
        if self.selected_files:
            self.update_title_from_first_file()
        else:
            self.title_input.clear()
    
    def add_new_tag(self):
        """添加新标签"""
        tag_name = self.new_tag_input.text().strip()
        if not tag_name:
            return
        
        try:
            tag = self.tag_service.create_tag(tag_name)
            if tag:
                item = QListWidgetItem(tag.name)
                item.setData(Qt.ItemDataRole.UserRole, tag.name)
                item.setForeground(Qt.GlobalColor.white)
                item.setBackground(Qt.GlobalColor.gray)
                self.tag_list.addItem(item)
                self.tag_list.setCurrentItem(item)
                self.new_tag_input.clear()
        except Exception as e:
            self.logger.error(f"添加标签失败: {e}")
            QMessageBox.warning(self, '警告', f'添加标签失败: {str(e)}')
    
    def start_upload(self):
        """开始上传"""
        if not self.selected_files:
            QMessageBox.warning(self, '提示', '请先选择要上传的文件')
            return
        
        if self.uploading:
            return
        
        self.uploading = True
        self.upload_button.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, len(self.selected_files))
        self.progress_bar.setValue(0)
        
        # 获取选中的标签
        selected_tags = []
        for item in self.tag_list.selectedItems():
            selected_tags.append(item.data(Qt.ItemDataRole.UserRole))
        
        # 获取选中的部门
        department_id = self.department_combo.currentData()
        
        # 上传文件
        success_count = 0
        failed_files = []
        
        for i, file_path in enumerate(self.selected_files):
            try:
                # 更新进度
                self.progress_bar.setValue(i)
                self.progress_bar.setFormat(f"上传中: {Path(file_path).name} (%p%)")
                
                title = self.title_input.text().strip()
                description = self.description_input.toPlainText().strip()
                
                # 如果是批量上传，使用文件名作为标题
                if len(self.selected_files) > 1:
                    title = Path(file_path).stem
                
                result = self.document_service.upload_document(
                    file_path=file_path,
                    title=title,
                    user_id=self.current_user.id if self.current_user else 1,
                    description=description or None,
                    tags=selected_tags if selected_tags else None,
                    department_id=department_id
                )
                
                if result:
                    success_count += 1
                else:
                    failed_files.append(Path(file_path).name)
                
            except Exception as e:
                self.logger.error(f"上传文件 {file_path} 失败: {e}")
                failed_files.append(Path(file_path).name)
        
        # 更新最终进度
        self.progress_bar.setValue(len(self.selected_files))
        
        # 显示结果
        if success_count > 0:
            message = f"成功上传 {success_count} 个文件"
            if failed_files:
                message += f"\n失败 {len(failed_files)} 个文件:\n" + "\n".join(failed_files[:5])
                if len(failed_files) > 5:
                    message += f"\n...还有 {len(failed_files) - 5} 个"
            
            QMessageBox.information(self, '上传完成', message)
            
            # 清空选择
            self.clear_selection()
        else:
            QMessageBox.warning(self, '上传失败', '所有文件上传失败，请检查文件格式和大小')
        
        self.uploading = False
        self.upload_button.setEnabled(True)
        self.progress_bar.setVisible(False)
    
    def clear_selection(self):
        """清空选择"""
        self.selected_files.clear()
        self.file_list.clear()
        self.title_input.clear()
        self.description_input.clear()
        self.tag_list.clearSelection()
        self.load_tags()
    
    def refresh(self):
        """刷新页面"""
        self.load_tags()
        self.load_departments()
    
    def apply_styles(self):
        """应用样式"""
        self.setStyleSheet("""
            QLineEdit, QTextEdit {
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 8px 12px;
                background-color: white;
                font-size: 13px;
            }
            
            QLineEdit:focus, QTextEdit:focus {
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
            
            QListWidget {
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: white;
            }
            
            QListWidget::item {
                padding: 5px;
            }
            
            QListWidget::item:selected {
                background-color: #007ACC;
                color: white;
            }
        """)


class DropZone(QFrame):
    """拖放上传区域"""
    
    files_dropped = pyqtSignal(list)
    
    def __init__(self, config: dict = None):
        super().__init__()
        self.config = config or {}
        self.setAcceptDrops(True)
        self.setMinimumHeight(200)
        
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        icon_label = QLabel('📁')
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setStyleSheet('font-size: 48px;')
        layout.addWidget(icon_label)
        
        text_label = QLabel('拖放文件到此处\n或点击下方按钮选择文件')
        text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        text_label.setStyleSheet('color: #666; font-size: 14px;')
        layout.addWidget(text_label)
        
        self.setLayout(layout)
        self.apply_styles()
    
    def apply_styles(self):
        """应用样式"""
        self.setStyleSheet("""
            QFrame {
                border: 2px dashed #ccc;
                border-radius: 10px;
                background-color: #fafafa;
            }
            QFrame:hover {
                border-color: #007ACC;
                background-color: #f0f8ff;
            }
        """)
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        """拖拽进入事件"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            # 高亮显示
            self.setStyleSheet("""
                QFrame {
                    border: 2px dashed #007ACC;
                    border-radius: 10px;
                    background-color: #e6f3ff;
                }
            """)
    
    def dragLeaveEvent(self, event):
        """拖拽离开事件"""
        # 恢复默认样式
        self.apply_styles()
    
    def dropEvent(self, event: QDropEvent):
        """拖放事件"""
        # 恢复默认样式
        self.apply_styles()
        
        urls = event.mimeData().urls()
        files = []
        for url in urls:
            if url.isLocalFile():
                files.append(url.toLocalFile())
        
        if files:
            self.files_dropped.emit(files)


# 导入QApplication
from PyQt6.QtWidgets import QApplication
