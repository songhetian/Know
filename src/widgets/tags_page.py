"""
标签管理页面
标签创建和管理页面
"""

import logging
from typing import Optional, List
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QListWidget, QListWidgetItem, QMessageBox,
    QInputDialog, QColorDialog, QFrame, QGridLayout
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QColor, QPalette

from .base_page import BasePage


class TagsPage(BasePage):
    """标签管理页面"""
    
    def __init__(self, tag_service, config: dict = None):
        super().__init__(config)
        self.tag_service = tag_service
        self.current_tags = []
        
        self.init_ui()
        self.apply_styles()
    
    def init_ui(self):
        """初始化UI界面"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 头部
        header = self.create_header('标签管理', '创建和管理文档标签')
        layout.addWidget(header)
        
        # 创建标签区域
        create_widget = QFrame()
        create_widget.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 15px;
            }
        """)
        create_layout = QGridLayout()
        create_layout.setSpacing(10)
        
        create_layout.addWidget(QLabel('标签名称:'), 0, 0)
        self.tag_name_input = QLineEdit()
        self.tag_name_input.setPlaceholderText('输入标签名称')
        create_layout.addWidget(self.tag_name_input, 0, 1)
        
        create_layout.addWidget(QLabel('标签颜色:'), 1, 0)
        self.color_button = QPushButton()
        self.color_button.setMinimumWidth(100)
        self.color_button.setStyleSheet('background-color: #007ACC; color: white;')
        self.color_button.clicked.connect(self.select_color)
        self.current_color = '#007ACC'
        create_layout.addWidget(self.color_button, 1, 1)
        
        create_layout.addWidget(QLabel('描述:'), 2, 0)
        self.description_input = QLineEdit()
        self.description_input.setPlaceholderText('可选，添加标签描述')
        create_layout.addWidget(self.description_input, 2, 1)
        
        create_button = QPushButton('创建标签')
        create_button.clicked.connect(self.create_tag)
        create_layout.addWidget(create_button, 3, 1)
        
        create_widget.setLayout(create_layout)
        layout.addWidget(create_widget)
        
        # 标签列表
        list_label = QLabel('现有标签:')
        layout.addWidget(list_label)
        
        self.tag_list = QListWidget()
        self.tag_list.setIconSize(Qt.QSize(20, 20))
        self.tag_list.itemDoubleClicked.connect(self.edit_tag)
        layout.addWidget(self.tag_list, 1)
        
        # 操作按钮
        button_layout = QHBoxLayout()
        
        edit_button = QPushButton('编辑标签')
        edit_button.clicked.connect(self.edit_selected_tag)
        button_layout.addWidget(edit_button)
        
        delete_button = QPushButton('删除标签')
        delete_button.clicked.connect(self.delete_selected_tag)
        button_layout.addWidget(delete_button)
        
        button_layout.addStretch()
        
        refresh_button = QPushButton('刷新')
        refresh_button.clicked.connect(self.refresh)
        button_layout.addWidget(refresh_button)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
        
        # 加载数据
        self.load_tags()
    
    def load_tags(self):
        """加载标签列表"""
        try:
            tags = self.tag_service.get_all_tags()
            self.current_tags = tags
            self.display_tags(tags)
        except Exception as e:
            self.logger.error(f"加载标签列表失败: {e}")
            QMessageBox.critical(self, '错误', f'加载标签列表失败: {str(e)}')
    
    def display_tags(self, tags: List):
        """显示标签列表"""
        self.tag_list.clear()
        
        for tag in tags:
            item = QListWidgetItem(f"🏷️  {tag.name}")
            item.setData(Qt.ItemDataRole.UserRole, tag)
            
            # 设置背景色
            color = QColor(tag.color)
            item.setBackground(color)
            
            # 根据亮度设置文字颜色
            brightness = (color.red() * 299 + color.green() * 587 + color.blue() * 114) / 1000
            if brightness > 128:
                item.setForeground(Qt.GlobalColor.black)
            else:
                item.setForeground(Qt.GlobalColor.white)
            
            item.setFont(QFont('', 11))
            self.tag_list.addItem(item)
    
    def select_color(self):
        """选择颜色"""
        color = QColorDialog.getColor(
            QColor(self.current_color),
            self,
            '选择标签颜色'
        )
        
        if color.isValid():
            self.current_color = color.name()
            self.color_button.setStyleSheet(f'background-color: {self.current_color}; color: white;')
    
    def create_tag(self):
        """创建标签"""
        name = self.tag_name_input.text().strip()
        description = self.description_input.text().strip()
        
        if not name:
            QMessageBox.warning(self, '提示', '请输入标签名称')
            return
        
        try:
            tag = self.tag_service.create_tag(
                name=name,
                color=self.current_color,
                description=description or None
            )
            
            if tag:
                self.tag_name_input.clear()
                self.description_input.clear()
                self.load_tags()
                QMessageBox.information(self, '成功', f'标签 "{name}" 创建成功')
            else:
                QMessageBox.warning(self, '失败', '创建标签失败')
                
        except Exception as e:
            self.logger.error(f"创建标签失败: {e}")
            QMessageBox.critical(self, '错误', f'创建标签失败: {str(e)}')
    
    def edit_tag(self, item: QListWidgetItem):
        """编辑标签（双击）"""
        tag = item.data(Qt.ItemDataRole.UserRole)
        self.show_edit_dialog(tag)
    
    def edit_selected_tag(self):
        """编辑选中的标签"""
        current_item = self.tag_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, '提示', '请先选择要编辑的标签')
            return
        
        tag = current_item.data(Qt.ItemDataRole.UserRole)
        self.show_edit_dialog(tag)
    
    def show_edit_dialog(self, tag):
        """显示编辑对话框"""
        dialog = TagEditDialog(tag, self)
        if dialog.exec():
            self.load_tags()
    
    def delete_selected_tag(self):
        """删除选中的标签"""
        current_item = self.tag_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, '提示', '请先选择要删除的标签')
            return
        
        tag = current_item.data(Qt.ItemDataRole.UserRole)
        
        reply = QMessageBox.question(
            self,
            '确认删除',
            f'确定要删除标签 "{tag.name}" 吗？',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                success = self.tag_service.delete_tag(tag.id)
                if success:
                    self.load_tags()
                    QMessageBox.information(self, '成功', '标签已删除')
                else:
                    QMessageBox.warning(self, '失败', '删除标签失败')
            except Exception as e:
                self.logger.error(f"删除标签失败: {e}")
                QMessageBox.critical(self, '错误', f'删除标签失败: {str(e)}')
    
    def refresh(self):
        """刷新页面"""
        self.load_tags()
    
    def apply_styles(self):
        """应用样式"""
        self.setStyleSheet("""
            QLineEdit {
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
            
            QListWidget {
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: white;
            }
            
            QListWidget::item {
                padding: 8px;
                margin: 2px;
                border-radius: 3px;
            }
            
            QListWidget::item:selected {
                border: 2px solid #333;
            }
        """)


class TagEditDialog(QWidget):
    """标签编辑对话框"""
    
    def __init__(self, tag, parent=None):
        super().__init__(parent)
        self.tag = tag
        self.result = None
        
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        from PyQt6.QtWidgets import QDialog, QFormLayout, QDialogButtonBox
        
        self.setWindowTitle('编辑标签')
        self.setMinimumWidth(300)
        
        layout = QFormLayout()
        
        self.name_input = QLineEdit(self.tag.name)
        layout.addRow('标签名称:', self.name_input)
        
        self.description_input = QLineEdit(self.tag.description or '')
        layout.addRow('描述:', self.description_input)
        
        self.color_button = QPushButton()
        self.color_button.setStyleSheet(f'background-color: {self.tag.color}; color: white;')
        self.color_button.clicked.connect(self.select_color)
        self.current_color = self.tag.color
        layout.addRow('颜色:', self.color_button)
        
        # 按钮
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
        
        self.setLayout(layout)
    
    def select_color(self):
        """选择颜色"""
        from PyQt6.QtWidgets import QColorDialog
        color = QColorDialog.getColor(
            QColor(self.current_color),
            self,
            '选择标签颜色'
        )
        
        if color.isValid():
            self.current_color = color.name()
            self.color_button.setStyleSheet(f'background-color: {self.current_color}; color: white;')
    
    def accept(self):
        """确认"""
        name = self.name_input.text().strip()
        description = self.description_input.text().strip()
        
        if not name:
            QMessageBox.warning(self, '提示', '请输入标签名称')
            return
        
        try:
            from src.services import TagService
            tag_service = TagService()
            
            tag_service.update_tag(
                self.tag.id,
                name=name,
                color=self.current_color,
                description=description or None
            )
            
            super().accept()
        except Exception as e:
            QMessageBox.critical(self, '错误', f'更新标签失败: {str(e)}')


# 导入QMessageBox
from PyQt6.QtWidgets import QMessageBox