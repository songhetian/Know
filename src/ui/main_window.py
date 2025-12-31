"""
主窗口
应用程序主界面
"""

import logging
from typing import Optional
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QStackedWidget, QMessageBox, QMenuBar, QMenu, QToolBar,
    QStatusBar, QSplitter
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QAction, QIcon, QFont, QPalette, QColor

from src.services import UserService, DocumentService, SearchService, TagService
from src.utils.config_manager import ConfigManager
from .sidebar import Sidebar
from .content_area import ContentArea


class MainWindow(QMainWindow):
    """主窗口"""
    
    logout_signal = pyqtSignal()  # 登出信号
    
    def __init__(self, config_manager: ConfigManager, user=None):
        super().__init__()
        self.config_manager = config_manager
        self.config = config_manager.get_ui_config()
        self.current_user = user
        
        # 初始化服务
        from src.services.session_service import SessionService
        from src.services.department_service import DepartmentService
        from src.services.quick_reply_service import QuickReplyService
        from src.services.favorite_service import FavoriteService
        from src.services.rating_service import RatingService
        
        self.session_service = SessionService()
        self.user_service = UserService()
        self.user_service.set_session_service(self.session_service)
        self.document_service = DocumentService(config_manager.get_storage_config().get('local_path'))
        self.search_service = SearchService(config_manager.get_search_config().get('enable_search_history'))
        self.tag_service = TagService()
        self.department_service = DepartmentService()
        self.quick_reply_service = QuickReplyService()
        self.favorite_service = FavoriteService()
        self.rating_service = RatingService()
        
        # 将服务注入到document_service中
        self.document_service.set_department_service(self.department_service)
        self.document_service.set_quick_reply_service(self.quick_reply_service)
        self.document_service.set_favorite_service(self.favorite_service)
        
        self.logger = logging.getLogger(__name__)
        
        # 初始化数据库连接
        self._init_database()
        
        self.init_ui()
        self.apply_styles()
        
        self.logger.info("主窗口初始化完成")
    
    def _init_database(self):
        """初始化数据库连接"""
        try:
            from src.database.connection import db_manager
            db_manager.initialize(self.config_manager.get_config())
            self.logger.info("数据库连接初始化成功")
        except Exception as e:
            self.logger.error(f"数据库连接初始化失败: {e}")
            QMessageBox.critical(self, '错误', f'无法连接到数据库: {str(e)}')
    
    def init_ui(self):
        """初始化UI界面"""
        self.setWindowTitle('知识库搜索系统')
        
        # 设置窗口大小
        window_size = self.config.get('window_size', [1200, 800])
        self.setMinimumSize(800, 600)
        if isinstance(window_size, list) and len(window_size) >= 2:
            self.resize(window_size[0], window_size[1])
        
        # 创建中心部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # 创建分割器
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 侧边栏
        self.sidebar = Sidebar(self.config)
        self.sidebar.setFixedWidth(200)
        splitter.addWidget(self.sidebar)
        
        # 内容区域
        self.content_area = ContentArea(
            self.document_service,
            self.search_service,
            self.tag_service,
            self.config
        )
        splitter.addWidget(self.content_area)
        
        # 设置分割器比例
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        
        main_layout.addWidget(splitter)
        central_widget.setLayout(main_layout)
        
        # 创建菜单栏
        self.create_menu_bar()
        
        # 创建工具栏
        self.create_toolbar()
        
        # 创建状态栏
        self.create_status_bar()
        
        # 连接侧边栏信号
        self.sidebar.page_changed.connect(self.on_page_changed)
    
    def create_menu_bar(self):
        """创建菜单栏"""
        menubar = self.menuBar()
        
        # 文件菜单
        file_menu = menubar.addMenu('文件(&F)')
        
        upload_action = QAction('上传文档(&U)', self)
        upload_action.setShortcut('Ctrl+U')
        upload_action.triggered.connect(lambda: self.sidebar.set_current_page('upload'))
        file_menu.addAction(upload_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction('退出(&X)', self)
        exit_action.setShortcut('Ctrl+Q')
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 搜索菜单
        search_menu = menubar.addMenu('搜索(&S)')
        
        search_action = QAction('搜索文档(&S)', self)
        search_action.setShortcut('Ctrl+F')
        search_action.triggered.connect(lambda: self.sidebar.set_current_page('search'))
        search_menu.addAction(search_action)
        
        # 视图菜单
        view_menu = menubar.addMenu('视图(&V)')
        
        docs_action = QAction('文档列表(&D)', self)
        docs_action.triggered.connect(lambda: self.sidebar.set_current_page('documents'))
        view_menu.addAction(docs_action)
        
        tags_action = QAction('标签管理(&T)', self)
        tags_action.triggered.connect(lambda: self.sidebar.set_current_page('tags'))
        view_menu.addAction(tags_action)
        
        # 帮助菜单
        help_menu = menubar.addMenu('帮助(&H)')
        
        about_action = QAction('关于(&A)', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def create_toolbar(self):
        """创建工具栏"""
        toolbar = QToolBar('主工具栏')
        toolbar.setMovable(False)
        self.addToolBar(toolbar)
        
        # 上传按钮
        upload_action = QAction('上传', self)
        upload_action.triggered.connect(lambda: self.sidebar.set_current_page('upload'))
        toolbar.addAction(upload_action)
        
        toolbar.addSeparator()
        
        # 搜索按钮
        search_action = QAction('搜索', self)
        search_action.triggered.connect(lambda: self.sidebar.set_current_page('search'))
        toolbar.addAction(search_action)
        
        # 文档列表按钮
        docs_action = QAction('文档', self)
        docs_action.triggered.connect(lambda: self.sidebar.set_current_page('documents'))
        toolbar.addAction(docs_action)
        
        toolbar.addSeparator()
        
        # 刷新按钮
        refresh_action = QAction('刷新', self)
        refresh_action.triggered.connect(self.refresh_current_page)
        toolbar.addAction(refresh_action)
    
    def create_status_bar(self):
        """创建状态栏"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        
        # 显示当前用户
        if self.current_user:
            user_info = f"当前用户: {self.current_user.username}"
            if self.current_user.is_admin():
                user_info += " (管理员)"
            self.status_bar.showMessage(user_info)
    
    def apply_styles(self):
        """应用样式"""
        primary_color = self.config.get('primary_color', '#007ACC')
        secondary_color = self.config.get('secondary_color', '#F0F0F0')
        
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: #f5f5f5;
                font-family: Microsoft YaHei, sans-serif;
            }}
            
            QMenuBar {{
                background-color: white;
                border-bottom: 1px solid #ddd;
                padding: 2px;
            }}
            
            QMenuBar::item {{
                padding: 5px 10px;
                background-color: transparent;
            }}
            
            QMenuBar::item:selected {{
                background-color: {primary_color};
                color: white;
            }}
            
            QToolBar {{
                background-color: white;
                border-bottom: 1px solid #ddd;
                spacing: 3px;
                padding: 2px;
            }}
            
            QStatusBar {{
                background-color: white;
                border-top: 1px solid #ddd;
            }}
            
            QSplitter::handle {{
                background-color: #ddd;
                width: 1px;
            }}
        """)
    
    def on_page_changed(self, page_name: str):
        """页面切换事件"""
        self.content_area.show_page(page_name)
        self.status_bar.showMessage(f"当前页面: {self.get_page_display_name(page_name)}")
    
    def get_page_display_name(self, page_name: str) -> str:
        """获取页面显示名称"""
        names = {
            'upload': '上传文档',
            'search': '搜索文档',
            'documents': '文档列表',
            'tags': '标签管理',
            'settings': '系统设置',
            'history': '搜索历史',
            'users': '用户管理',
            'profile': '个人中心'
        }
        return names.get(page_name, page_name)
    
    def refresh_current_page(self):
        """刷新当前页面"""
        current_page = self.content_area.current_page
        self.content_area.show_page(current_page)
        self.status_bar.showMessage(f"已刷新: {self.get_page_display_name(current_page)}")
    
    def show_about(self):
        """显示关于对话框"""
        QMessageBox.about(
            self,
            '关于',
            '知识库搜索系统 v1.0\n\n'
            '一个功能完整的本地知识库搜索系统\n'
            '支持多种文档格式的上传和全文搜索\n\n'
            '技术栈:\n'
            '- PySide6 (GUI)\n'
            '- SQLAlchemy (ORM)\n'
            '- MySQL (数据库)\n'
            '- pdfplumber, python-docx (文档解析)'
        )
    
    def closeEvent(self, event):
        """关闭事件"""
        reply = QMessageBox.question(
            self,
            '确认退出',
            '确定要退出系统吗？',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # 关闭数据库连接
            from src.database.connection import db_manager
            db_manager.close()
            
            self.logger.info("应用程序退出")
            event.accept()
        else:
            event.ignore()
    
    def set_current_user(self, user):
        """设置当前用户"""
        self.current_user = user
        self.content_area.set_current_user(user)
        self.sidebar.set_current_user(user)
        # 将服务也传递给内容区域
        self.content_area.quick_reply_service = self.quick_reply_service
        self.content_area.favorite_service = self.favorite_service
        self.content_area.rating_service = self.rating_service
        self.create_status_bar()
