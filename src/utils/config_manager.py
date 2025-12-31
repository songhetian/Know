"""
配置管理模块
负责加载和管理应用程序配置
"""
import json
import os
from typing import Dict, Any, Optional
from pathlib import Path


class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_file: str = None):
        """初始化配置管理器"""
        if config_file is None:
            # 获取项目根目录
            self.project_root = Path(__file__).parent.parent.parent
            config_file = self.project_root / "config" / "config.json"
        
        self.config_file = Path(config_file)
        self._config = {}
        self.load_config()
    
    def load_config(self) -> None:
        """加载配置文件"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self._config = json.load(f)
            else:
                self._config = self._get_default_config()
                self.save_config()
        except Exception as e:
            print(f"加载配置文件失败: {e}")
            self._config = self._get_default_config()
    
    def save_config(self) -> None:
        """保存配置文件"""
        try:
            # 确保配置目录存在
            self.config_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"保存配置文件失败: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值"""
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any) -> None:
        """设置配置值"""
        keys = key.split('.')
        config = self._config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    def get_database_config(self) -> Dict[str, Any]:
        """获取数据库配置"""
        return self.get('database', {})
    
    def get_storage_config(self) -> Dict[str, Any]:
        """获取存储配置"""
        return self.get('storage', {})
    
    def get_search_config(self) -> Dict[str, Any]:
        """获取搜索配置"""
        return self.get('search', {})
    
    def get_security_config(self) -> Dict[str, Any]:
        """获取安全配置"""
        return self.get('security', {})
    
    def get_ui_config(self) -> Dict[str, Any]:
        """获取UI配置"""
        return self.get('ui', {})
    
    def get_logging_config(self) -> Dict[str, Any]:
        """获取日志配置"""
        return self.get('logging', {})
    
    def _get_default_config(self) -> Dict[str, Any]:
        """获取默认配置"""
        return {
            "database": {
                "host": "localhost",
                "port": 3306,
                "database": "knowledge_base",
                "username": "root",
                "password": "",
                "charset": "utf8mb4",
                "pool_size": 10,
                "max_overflow": 20,
                "pool_timeout": 30,
                "pool_recycle": 3600
            },
            "storage": {
                "local_path": "./uploads",
                "network_path": "",
                "enable_network_storage": False,
                "max_file_size": 52428800,
                "allowed_extensions": ["pdf", "doc", "docx", "txt", "ppt", "pptx", "xls", "xlsx"],
                "thumbnail_size": [200, 200]
            },
            "search": {
                "results_per_page": 20,
                "highlight_snippet_length": 200,
                "enable_search_history": True,
                "search_timeout": 30
            },
            "security": {
                "password_min_length": 6,
                "session_timeout": 3600,
                "max_login_attempts": 5,
                "lockout_duration": 300
            },
            "ui": {
                "theme": "light",
                "window_size": [1200, 800],
                "font_family": "Microsoft YaHei",
                "font_size": 10,
                "primary_color": "#007ACC",
                "secondary_color": "#F0F0F0",
                "accent_color": "#4ECDC4",
                "warning_color": "#FF6B6B",
                "success_color": "#45B7D1"
            },
            "logging": {
                "level": "INFO",
                "file": "./logs/app.log",
                "max_size": 10485760,
                "backup_count": 5,
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
            }
        }


# 全局配置实例
config = ConfigManager()