"""
内容区域
主内容显示区域
"""

import logging
from typing import Optional
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QStackedWidget, QLabel
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont


class ContentArea(QWidget):
    """内容区域"""
    
    def __init__(self, document_service, search_service, tag_service, config: dict = None):
        super().__init__()
        self.document_service = document_service
        self.search_service = search_service
        self.tag_service = tag_service
        self.config = config or {}
        self.current_user = None
        self.current_page = 'search'
        self.logger = logging.getLogger(__name__)
        
        # 初始化服务
        from src.services import DepartmentService, QuickReplyService, FavoriteService, RatingService
        self.department_service = DepartmentService()
        self.quick_reply_service = QuickReplyService()
        self.favorite_service = FavoriteService()
        self.rating_service = RatingService()
        
        self.pages = {}
        
        self.init_ui()
        self.apply_styles()
    
    def init_ui(self):
        """初始化UI界面"""
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # 创建页面堆栈
        self.stack = QStackedWidget()
        
        # 创建各个页面
        self.create_pages()
        
        layout.addWidget(self.stack)
        self.setLayout(layout)
        
        # 显示默认页面
        self.show_page('search')
    
    def create_pages(self):
        """创建各个页面"""
        from src.widgets import (
            SearchPage, UploadPage, DocumentsPage, 
            TagsPage, HistoryPage, SettingsPage, UsersPage, ProfilePage, SessionsPage,
            QuickReplyPage, DepartmentPage, FavoritesPage
        )
        
        # 搜索页面
        self.pages['search'] = SearchPage(
            self.search_service,
            self.document_service,
            self.config
        )
        self.stack.addWidget(self.pages['search'])
        
        # 上传页面
        self.pages['upload'] = UploadPage(
            self.document_service,
            self.tag_service,
            self.config
        )
        self.stack.addWidget(self.pages['upload'])
        
        # 文档列表页面
        self.pages['documents'] = DocumentsPage(
            self.document_service,
            self.tag_service,
            self.config
        )
        self.stack.addWidget(self.pages['documents'])
        
        # 标签管理页面
        self.pages['tags'] = TagsPage(
            self.tag_service,
            self.config
        )
        self.stack.addWidget(self.pages['tags'])
        
        # 搜索历史页面
        self.pages['history'] = HistoryPage(
            self.search_service,
            self.config
        )
        self.stack.addWidget(self.pages['history'])
        
        # 用户管理页面（仅管理员可见）
        self.pages['users'] = UsersPage(
            self.document_service.user_service,
            self.config
        )
        self.stack.addWidget(self.pages['users'])
        
        # 会话管理页面（仅管理员）
        self.pages['sessions'] = SessionsPage(
            self.document_service.user_service.session_service if hasattr(self.document_service.user_service, 'session_service') else None,
            self.config
        )
        self.stack.addWidget(self.pages['sessions'])
        
        # 快捷回复页面
        self.pages['quick_reply'] = QuickReplyPage(
            self.quick_reply_service,
            self.config
        )
        self.stack.addWidget(self.pages['quick_reply'])
        
        # 部门管理页面（仅管理员）
        self.pages['departments'] = DepartmentPage(
            self.department_service,
            self.config
        )
        self.stack.addWidget(self.pages['departments'])
        
        # 收藏页面
        self.pages['favorites'] = FavoritesPage(
            self.favorite_service,
            self.document_service,
            self.config
        )
        self.stack.addWidget(self.pages['favorites'])
        
        # 个人中心页面
        self.pages['profile'] = ProfilePage(
            self.document_service.user_service,
            self.config
        )
        self.stack.addWidget(self.pages['profile'])
        
        # 系统设置页面
        self.pages['settings'] = SettingsPage(
            self.config
        )
        self.stack.addWidget(self.pages['settings'])
    
    def show_page(self, page_name: str):
        """显示指定页面"""
        if page_name in self.pages:
            self.current_page = page_name
            page = self.pages[page_name]
            
            # 如果页面有刷新方法，调用它
            if hasattr(page, 'refresh'):
                page.refresh()
            
            self.stack.setCurrentWidget(page)
        else:
            self.logger.warning(f"页面不存在: {page_name}")
    
    def set_current_user(self, user):
        """设置当前用户"""
        self.current_user = user
        for page_name, page in self.pages.items():
            if hasattr(page, 'set_current_user'):
                page.set_current_user(user)
    
    def apply_styles(self):
        """应用样式"""
        self.setStyleSheet("""
            QWidget {
                background-color: #f5f5f5;
                font-family: Microsoft YaHei, sans-serif;
            }
        """)