"""
快捷回复页面
客服常用回复模板管理
"""

import logging
from typing import Optional
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTextEdit, QLineEdit, QComboBox, QListWidget, QListWidgetItem,
    QMessageBox, QSplitter, QGroupBox, QGridLayout, QCheckBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from .base_page import BasePage


class QuickReplyPage(BasePage):
    """快捷回复页面"""
    
    def __init__(self, quick_reply_service, config: dict = None):
        super().__init__(config)
        self.quick_reply_service = quick_reply_service
        self.quick_replies = []
        self.current_reply = None
        
        self.init_ui()
        self.apply_styles()
        self.load_replies()
    
    def init_ui(self):
        """初始化UI界面"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 头部
        header = self.create_header('快捷回复', '管理常用客服回复模板')
        layout.addWidget(header)
        
        # 主内容区域
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 左侧：回复列表
        left_widget = QWidget()
        left_layout = QVBoxLayout()
        left_layout.setSpacing(10)
        
        # 分类筛选
        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel('分类:'))
        self.category_combo = QComboBox()
        self.category_combo.addItem('全部', '')
        self.category_combo.addItem('常用', '常用')
        self.category_combo.addItem('问候', '问候')
        self.category_combo.addItem('问题', '问题')
        self.category_combo.addItem('结束语', '结束语')
        self.category_combo.currentIndexChanged.connect(self.filter_replies)
        filter_layout.addWidget(self.category_combo)
        
        filter_layout.addStretch()
        
        new_button = QPushButton('➕ 新建')
        new_button.clicked.connect(self.new_reply)
        filter_layout.addWidget(new_button)
        
        left_layout.addLayout(filter_layout)
        
        # 回复列表
        self.reply_list = QListWidget()
        self.reply_list.itemClicked.connect(self.on_reply_selected)
        left_layout.addWidget(self.reply_list, 1)
        
        left_widget.setLayout(left_layout)
        splitter.addWidget(left_widget)
        
        # 右侧：编辑区域
        right_widget = QWidget()
        right_layout = QVBoxLayout()
        right_layout.setSpacing(10)
        
        # 编辑表单
        form_layout = QGridLayout()
        form_layout.setSpacing(10)
        
        form_layout.addWidget(QLabel('标题:'), 0, 0)
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText('回复标题')
        form_layout.addWidget(self.title_input, 0, 1)
        
        form_layout.addWidget(QLabel('分类:'), 1, 0)
        self.category_input = QComboBox()
        self.category_input.addItem('常用', '常用')
        self.category_input.addItem('问候', '问候')
        self.category_input.addItem('问题', '问题')
        self.category_input.addItem('结束语', '结束语')
        form_layout.addWidget(self.category_input, 1, 1)
        
        form_layout.addWidget(QLabel('是否公开:'), 2, 0)
        self.is_public_checkbox = QCheckBox('公开（所有用户可见）')
        form_layout.addWidget(self.is_public_checkbox, 2, 1)
        
        right_layout.addLayout(form_layout)
        
        # 内容编辑
        right_layout.addWidget(QLabel('回复内容:'))
        self.content_editor = QTextEdit()
        self.content_editor.setPlaceholderText('输入回复内容，支持变量如 {客户姓名} 等')
        self.content_editor.setMinimumHeight(200)
        right_layout.addWidget(self.content_editor, 1)
        
        # 操作按钮
        button_layout = QHBoxLayout()
        
        save_button = QPushButton('💾 保存')
        save_button.clicked.connect(self.save_reply)
        button_layout.addWidget(save_button)
        
        delete_button = QPushButton('🗑️ 删除')
        delete_button.clicked.connect(self.delete_reply)
        button_layout.addWidget(delete_button)
        
        button_layout.addStretch()
        
        # 复制按钮
        copy_button = QPushButton('📋 复制到剪贴板')
        copy_button.setStyleSheet('background-color: #007ACC; color: white; border: none; border-radius: 4px; padding: 6px 15px;')
        copy_button.clicked.connect(self.copy_to_clipboard)
        button_layout.addWidget(copy_button)
        
        right_layout.addLayout(button_layout)
        
        right_widget.setLayout(right_layout)
        splitter.addWidget(right_widget)
        
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        
        layout.addWidget(splitter, 1)
        
        self.setLayout(layout)
    
    def load_replies(self):
        """加载快捷回复列表"""
        try:
            if self.quick_reply_service and self.current_user:
                self.quick_replies = self.quick_reply_service.get_all_replies(self.current_user.id)
                self.display_replies()
            else:
                self.quick_replies = []
                self.display_replies()
        except Exception as e:
            self.logger.error(f"加载快捷回复失败: {e}")
            self.quick_replies = []
            self.display_replies()
    
    def display_replies(self):
        """显示回复列表"""
        self.reply_list.clear()
        
        for reply in self.quick_replies:
            item = QListWidgetItem(f"{reply.title} ({reply.category})")
            item.setData(Qt.ItemDataRole.UserRole, reply)
            self.reply_list.addItem(item)
    
    def filter_replies(self):
        """筛选回复"""
        category = self.category_combo.currentData()
        # 这里应该根据分类筛选
        self.display_replies()
    
    def on_reply_selected(self, item):
        """选中回复"""
        reply = item.data(Qt.ItemDataRole.UserRole)
        self.current_reply = reply
        
        # 填充表单
        self.title_input.setText(reply.title or '')
        self.content_editor.setPlainText(reply.content or '')
        
        # 设置分类
        category = reply.category or '常用'
        index = self.category_input.findData(category)
        if index >= 0:
            self.category_input.setCurrentIndex(index)
        
        # 设置是否公开
        self.is_public_checkbox.setChecked(reply.is_public)
    
    def new_reply(self):
        """新建回复"""
        self.current_reply = None
        self.title_input.clear()
        self.content_editor.clear()
        self.category_input.setCurrentIndex(0)
        self.is_public_checkbox.setChecked(False)
    
    def save_reply(self):
        """保存回复"""
        title = self.title_input.text().strip()
        content = self.content_editor.toPlainText().strip()
        category = self.category_input.currentData()
        is_public = self.is_public_checkbox.isChecked()
        
        if not title or not content:
            QMessageBox.warning(self, '提示', '请填写标题和内容')
            return
        
        try:
            if self.current_user:
                if self.current_reply:
                    # 更新
                    result = self.quick_reply_service.update_quick_reply(
                        self.current_reply.id,
                        title=title,
                        content=content,
                        category=category,
                        is_public=is_public
                    )
                else:
                    # 新建
                    result = self.quick_reply_service.create_quick_reply(
                        user_id=self.current_user.id,
                        title=title,
                        content=content,
                        category=category,
                        is_public=is_public
                    )
                
                if result:
                    QMessageBox.information(self, '成功', '快捷回复已保存')
                    self.load_replies()
                else:
                    QMessageBox.warning(self, '失败', '保存失败')
            else:
                QMessageBox.warning(self, '提示', '请先登录')
        except Exception as e:
            self.logger.error(f"保存快捷回复失败: {e}")
            QMessageBox.critical(self, '错误', f'保存失败: {str(e)}')
    
    def delete_reply(self):
        """删除回复"""
        if not self.current_reply:
            QMessageBox.warning(self, '提示', '请先选择要删除的回复')
            return
        
        reply = QMessageBox.question(
            self,
            '确认删除',
            f'确定要删除快捷回复 "{self.current_reply.title}" 吗？',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                result = self.quick_reply_service.delete_quick_reply(self.current_reply.id)
                if result:
                    QMessageBox.information(self, '成功', '快捷回复已删除')
                    self.new_reply()
                    self.load_replies()
                else:
                    QMessageBox.warning(self, '失败', '删除失败')
            except Exception as e:
                self.logger.error(f"删除快捷回复失败: {e}")
                QMessageBox.critical(self, '错误', f'删除失败: {str(e)}')
    
    def copy_to_clipboard(self):
        """复制到剪贴板"""
        content = self.content_editor.toPlainText().strip()
        
        if not content:
            QMessageBox.warning(self, '提示', '没有可复制的内容')
            return
        
        from src.utils.clipboard_utils import ClipboardUtils
        ClipboardUtils.copy_text(content)
        
        # 更新使用次数
        if self.current_reply and self.quick_reply_service:
            try:
                self.quick_reply_service.increment_usage(self.current_reply.id)
            except Exception as e:
                self.logger.error(f"更新使用次数失败: {e}")
    
    def refresh(self):
        """刷新页面"""
        self.load_replies()