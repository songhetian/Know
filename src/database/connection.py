"""
数据库连接管理模块
提供数据库连接池和基础数据库操作
"""

import logging
import threading
from contextlib import contextmanager
from typing import Optional, Dict, Any, List
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.pool import QueuePool
from sqlalchemy.exc import SQLAlchemyError, DisconnectionError
import json


class DatabaseManager:
    """数据库连接管理器"""
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if hasattr(self, '_initialized'):
            return
            
        self._initialized = True
        self._engine = None
        self._session_factory = None
        self._config = None
        self._logger = logging.getLogger(__name__)
    
    def initialize(self, config: Dict[str, Any]):
        """初始化数据库连接"""
        try:
            self._config = config
            db_config = config['database']
            
            # 构建连接字符串
            connection_string = (
                f"mysql+pymysql://{db_config['username']}:{db_config['password']}"
                f"@{db_config['host']}:{db_config['port']}/{db_config['database']}"
                f"?charset={db_config['charset']}"
            )
            
            # 创建引擎
            self._engine = create_engine(
                connection_string,
                poolclass=QueuePool,
                pool_size=db_config.get('pool_size', 10),
                max_overflow=db_config.get('max_overflow', 20),
                pool_timeout=db_config.get('pool_timeout', 30),
                pool_recycle=db_config.get('pool_recycle', 3600),
                pool_pre_ping=True,  # 连接前检查
                echo=False  # 设置为True可看到SQL语句
            )
            
            # 创建会话工厂
            self._session_factory = scoped_session(
                sessionmaker(bind=self._engine)
            )
            
            # 测试连接
            self.test_connection()
            self._logger.info("数据库连接初始化成功")
            
        except Exception as e:
            self._logger.error(f"数据库连接初始化失败: {e}")
            raise
    
    def test_connection(self):
        """测试数据库连接"""
        try:
            with self._engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            self._logger.info("数据库连接测试成功")
        except Exception as e:
            self._logger.error(f"数据库连接测试失败: {e}")
            raise
    
    @contextmanager
    def get_session(self):
        """获取数据库会话上下文管理器"""
        if self._session_factory is None:
            raise RuntimeError("数据库连接未初始化")
        
        session = self._session_factory()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            self._logger.error(f"数据库操作失败: {e}")
            raise
        finally:
            self._session_factory.remove()
    
    def execute_query(self, query: str, params: Optional[Dict] = None) -> List[Dict]:
        """执行查询语句"""
        try:
            with self.get_session() as session:
                result = session.execute(text(query), params or {})
                columns = result.keys()
                return [dict(zip(columns, row)) for row in result]
        except Exception as e:
            self._logger.error(f"查询执行失败: {e}")
            raise
    
    def execute_update(self, query: str, params: Optional[Dict] = None) -> int:
        """执行更新语句"""
        try:
            with self.get_session() as session:
                result = session.execute(text(query), params or {})
                return result.rowcount
        except Exception as e:
            self._logger.error(f"更新执行失败: {e}")
            raise
    
    def close(self):
        """关闭数据库连接"""
        if self._engine:
            self._engine.dispose()
            self._logger.info("数据库连接已关闭")
    
    def get_engine(self):
        """获取SQLAlchemy引擎"""
        if self._engine is None:
            raise RuntimeError("数据库连接未初始化")
        return self._engine


# 全局数据库管理器实例
db_manager = DatabaseManager()