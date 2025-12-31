#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
知识库搜索系统 - 主入口
Knowledge Base Search System - Main Entry Point
"""

import sys
import os
import logging
from pathlib import Path

# 添加src目录到Python路径
project_root = Path(__file__).parent
src_path = project_root / "src"
sys.path.insert(0, str(src_path))

from PyQt6.QtWidgets import QApplication
from src.ui.login_window import LoginWindow
from src.ui.main_window import MainWindow
from src.utils.config_manager import ConfigManager
from src.utils.logger import setup_logging
from src.services import UserService


def main():
    """应用程序主入口"""
    # 确保必要的目录存在
    os.makedirs("uploads", exist_ok=True)
    os.makedirs("logs", exist_ok=True)
    os.makedirs("temp", exist_ok=True)
    
    # 加载配置
    config_manager = ConfigManager()
    config = config_manager.get_config()
    
    # 设置日志
    setup_logging(config.get("logging", {}))
    logger = logging.getLogger(__name__)
    logger.info("知识库搜索系统启动")
    
    # 创建QApplication
    app = QApplication(sys.argv)
    app.setApplicationName("知识库搜索系统")
    app.setApplicationVersion("1.0")
    app.setOrganizationName("Knowledge Base Team")
    
    # 设置应用样式
    app.setStyle("Fusion")
    
    # 创建登录窗口
    user_service = UserService()
    login_window = LoginWindow(user_service, config.get("ui", {}))
    
    # 登录成功后显示主窗口
    def on_login_success(user):
        logger.info(f"用户 {user.username} 登录成功，切换到主窗口")
        login_window.hide()
        
        # 创建主窗口
        main_window = MainWindow(config_manager, user)
        main_window.show()
        
        # 主窗口关闭时退出应用
        def on_main_window_closed():
            logger.info("主窗口关闭，退出应用")
            app.quit()
        
        main_window.closeEvent = lambda event: on_main_window_closed()
    
    # 连接登录成功信号
    login_window.login_successful.connect(on_login_success)
    
    # 显示登录窗口
    login_window.show()
    logger.info("登录窗口已显示")
    
    # 运行应用
    try:
        return_code = app.exec()
        logger.info(f"应用程序退出，返回码: {return_code}")
        return return_code
    except Exception as e:
        logger.error(f"应用程序运行时发生错误: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())