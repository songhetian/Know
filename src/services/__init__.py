"""
业务逻辑层包
包含所有服务类
"""

from .base_service import BaseService
from .user_service import UserService
from .document_service import DocumentService
from .search_service import SearchService
from .tag_service import TagService
from .session_service import SessionService
from .department_service import DepartmentService
from .quick_reply_service import QuickReplyService
from .favorite_service import FavoriteService
from .rating_service import RatingService

__all__ = [
    'BaseService',
    'UserService',
    'DocumentService',
    'SearchService',
    'TagService',
    'SessionService',
    'DepartmentService',
    'QuickReplyService',
    'FavoriteService',
    'RatingService'
]