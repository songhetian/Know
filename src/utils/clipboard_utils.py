"""
剪贴板工具类
用于一键复制功能
"""

import logging
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QClipboard


class ClipboardUtils:
    """剪贴板工具类"""
    
    @staticmethod
    def copy_text(text: str, show_notification: bool = True) -> bool:
        """
        复制文本到剪贴板
        
        Args:
            text: 要复制的文本
            show_notification: 是否显示通知
            
        Returns:
            是否复制成功
        """
        try:
            clipboard = QApplication.clipboard()
            clipboard.setText(text)
            
            if show_notification:
                from .toast import Toast
                # 获取当前活动窗口
                active_window = QApplication.activeWindow()
                if active_window:
                    Toast.show(active_window, '已复制到剪贴板', Toast.SUCCESS)
            
            return True
        except Exception as e:
            logging.error(f"复制到剪贴板失败: {e}")
            return False
    
    @staticmethod
    def copy_html(html: str, plain_text: str = None, show_notification: bool = True) -> bool:
        """
        复制HTML格式内容到剪贴板
        
        Args:
            html: HTML内容
            plain_text: 纯文本（作为备用）
            show_notification: 是否显示通知
            
        Returns:
            是否复制成功
        """
        try:
            clipboard = QApplication.clipboard()
            mime_data = clipboard.mimeData()
            mime_data.setHtml(html)
            
            if plain_text:
                mime_data.setText(plain_text)
            
            clipboard.setMimeData(mime_data)
            
            if show_notification:
                from .toast import Toast
                active_window = QApplication.activeWindow()
                if active_window:
                    Toast.show(active_window, '已复制到剪贴板', Toast.SUCCESS)
            
            return True
        except Exception as e:
            logging.error(f"复制HTML到剪贴板失败: {e}")
            return False
    
    @staticmethod
    def get_text() -> str:
        """获取剪贴板中的文本"""
        try:
            clipboard = QApplication.clipboard()
            return clipboard.text()
        except Exception as e:
            logging.error(f"获取剪贴板文本失败: {e}")
            return ""
    
    @staticmethod
    def clear() -> bool:
        """清空剪贴板"""
        try:
            clipboard = QApplication.clipboard()
            clipboard.clear()
            return True
        except Exception as e:
            logging.error(f"清空剪贴板失败: {e}")
            return False