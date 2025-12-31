"""
数据模型包
包含所有ORM模型定义
"""

from .user import User
from .tag import Tag
from .document import Document, DocumentContent, DocumentTag
from .search_history import SearchHistory
from .system_config import SystemConfig
from .login_session import LoginSession, OperationLog
from .quick_reply import QuickReply
from .favorites import Favorite, DocumentRating
from .department import Department, DepartmentPermission

__all__ = [
    'User',
    'Tag',
    'Document',
    'DocumentContent',
    'DocumentTag',
    'SearchHistory',
    'SystemConfig',
    'LoginSession',
    'OperationLog',
    'QuickReply',
    'Favorite',
    'DocumentRating',
    'Department',
    'DepartmentPermission'
]