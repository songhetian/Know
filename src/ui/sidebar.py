"""
侧边栏
左侧导航菜单
"""

import logging
from typing import Optional
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QListWidget, QListWidgetItem,
    QLabel, QFrame, QHBoxLayout
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QIcon, QFont, QPalette, QColor


class Sidebar(QWidget):
    """侧边栏导航"""
    
    page_changed = pyqtSignal(str)  # 页面切换信号
    
    def __init__(self, config: dict = None):
        super().__init__()
        self.config = config or {}
        self.current_page = 'search'
        self.current_user = None
        self.logger = logging.getLogger(__name__)
        
        self.init_ui()
        self.apply_styles()
    
    def init_ui(self):
        """初始化UI界面"""
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # 标题区域
        title_widget = QWidget()
        title_layout = QHBoxLayout()
        title_layout.setContentsMargins(15, 20, 15, 20)
        
        title_label = QLabel('知识库')
        title_label.setFont(QFont('', 14, QFont.Weight.Bold))
        title_layout.addWidget(title_label)
        
        title_widget.setLayout(title_layout)
        title_widget.setStyleSheet("""
            QWidget {
                background-color: #2c3e50;
                color: white;
            }
        """)
        layout.addWidget(title_widget)
        
        # 导航列表
        self.nav_list = QListWidget()
        self.nav_list.setFrameShape(QFrame.Shape.NoFrame)
        self.nav_list.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        
        # 添加导航项
        self.add_nav_item('search', '🔍 搜索文档')
        self.add_nav_item('upload', '📤 上传文档')
        self.add_nav_item('documents', '📄 文档列表')
        self.add_nav_item('tags', '🏷️ 标签管理')
        self.add_nav_item('history', '📜 搜索历史')
        
        # 分隔线
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(separator)
        
        # 客服功能
        self.add_nav_item('quick_reply', '💬 快捷回复')
        self.add_nav_item('favorites', '⭐ 我的收藏')
        
        # 分隔线
        separator2 = QFrame()
        separator2.setFrameShape(QFrame.Shape.HLine)
        separator2.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(separator2)
        
        # 管理员专用菜单
        self.add_nav_item('users', '👥 用户管理', admin_only=True)
        self.add_nav_item('sessions', '🔐 会话管理', admin_only=True)
        self.add_nav_item('departments', '🏢 部门管理', admin_only=True)
        self.add_nav_item('profile', '👤 个人中心')
        self.add_nav_item('settings', '⚙️ 系统设置')
        
        # 连接点击信号
        self.nav_list.itemClicked.connect(self.on_item_clicked)
        
        layout.addWidget(self.nav_list)
        
        # 底部信息
        bottom_widget = QWidget()
        bottom_layout = QVBoxLayout()
        bottom_layout.setContentsMargins(15, 10, 15, 10)
        
        version_label = QLabel('v1.0.0')
        version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version_label.setStyleSheet('color: #999; font-size: 10px;')
        bottom_layout.addWidget(version_label)
        
        bottom_widget.setLayout(bottom_layout)
        layout.addWidget(bottom_widget)
        
        self.setLayout(layout)
    
    def add_nav_item(self, page_name: str, display_name: str, admin_only: bool = False):
        """添加导航项"""
        item = QListWidgetItem(display_name)
        item.setData(Qt.ItemDataRole.UserRole, page_name)
        item.setData(Qt.ItemDataRole.UserRole + 1, admin_only)  # 存储是否仅管理员可见
        item.setSizeHint(QSize(0, 45))
        item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        
        # 如果是管理员专用且当前用户不是管理员，隐藏该项
        if admin_only and (not self.current_user or not self.current_user.is_admin()):
            item.setHidden(True)
        
        self.nav_list.addItem(item)
    
    def on_item_clicked(self, item: QListWidgetItem):
        """导航项点击事件"""
        page_name = item.data(Qt.ItemDataRole.UserRole)
        if page_name != self.current_page:
            self.current_page = page_name
            self.page_changed.emit(page_name)
            self.update_selection()
    
    def set_current_page(self, page_name: str):
        """设置当前页面"""
        if page_name != self.current_page:
            self.current_page = page_name
            self.page_changed.emit(page_name)
            self.update_selection()
    
    def update_selection(self):
        """更新选中状态"""
        for i in range(self.nav_list.count()):
            item = self.nav_list.item(i)
            page_name = item.data(Qt.ItemDataRole.UserRole)
            if page_name == self.current_page:
                self.nav_list.setCurrentItem(item)
                break
    
    def set_current_user(self, user):
        """设置当前用户"""
        self.current_user = user
        
        # 根据用户角色显示/隐藏菜单项
        for i in range(self.nav_list.count()):
            item = self.nav_list.item(i)
            admin_only = item.data(Qt.ItemDataRole.UserRole + 1)
            
            if admin_only:
                # 管理员专用项
                item.setHidden(not (user and user.is_admin()))
    
    def apply_styles(self):
        """应用样式"""
        primary_color = self.config.get('primary_color', '#007ACC')
        
        self.nav_list.setStyleSheet(f"""
            QListWidget {{
                background-color: white;
                border: none;
                outline: none;
            }}
            
            QListWidget::item {{
                padding: 0 15px;
                border: none;
                color: #333;
                font-size: 13px;
            }}
            
            QListWidget::item:hover {{
                background-color: #f0f0f0;
            }}
            
            QListWidget::item:selected {{
                background-color: {primary_color};
                color: white;
                border-left: 4px solid {primary_color};
            }}
            
            QListWidget::item:selected:!active {{
                background-color: {primary_color};
                color: white;
            }}
            
            QScrollBar:vertical {{
                border: none;
                background: white;
                width: 8px;
                margin: 0px;
            }}
            
            QScrollBar::handle:vertical {{
                background: #ddd;
                min-height: 30px;
                border-radius: 4px;
            }}
            
            QScrollBar::handle:vertical:hover {{
                background: #bbb;
            }}
            
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
        """)