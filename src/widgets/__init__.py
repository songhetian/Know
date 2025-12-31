"""
自定义UI组件包
包含所有自定义页面和组件
"""

from .base_page import BasePage
from .search_page import SearchPage
from .upload_page import UploadPage
from .documents_page import DocumentsPage
from .tags_page import TagsPage
from .history_page import HistoryPage
from .settings_page import SettingsPage
from .users_page import UsersPage
from .profile_page import ProfilePage
from .sessions_page import SessionsPage
from .quick_reply_page import QuickReplyPage
from .department_page import DepartmentPage
from .favorites_page import FavoritesPage

__all__ = [
    'BasePage',
    'SearchPage',
    'UploadPage',
    'DocumentsPage',
    'TagsPage',
    'HistoryPage',
    'SettingsPage',
    'UsersPage',
    'ProfilePage',
    'SessionsPage',
    'QuickReplyPage',
    'DepartmentPage',
    'FavoritesPage'
]