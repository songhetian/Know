"""
服务基类
定义所有服务的公共属性和方法
"""

import logging
from typing import Optional
from sqlalchemy.orm import Session
from src.database.connection import db_manager


class BaseService:
    """服务基类"""
    
    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def get_session(self) -> Session:
        """获取数据库会话"""
        return db_manager.get_session().__enter__()
    
    def close_session(self, session: Session, commit: bool = True) -> None:
        """关闭数据库会话"""
        try:
            if commit:
                session.commit()
            else:
                session.rollback()
        finally:
            session.close()
    
    def log_error(self, error: Exception, context: str = "") -> None:
        """记录错误日志"""
        self.logger.error(f"{context}: {error}", exc_info=True)
    
    def log_info(self, message: str) -> None:
        """记录信息日志"""
        self.logger.info(message)
    
    def log_warning(self, message: str) -> None:
        """记录警告日志"""
        self.logger.warning(message)