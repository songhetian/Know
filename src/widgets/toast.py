"""
Toast消息提示组件
显示短暂的通知消息
"""

from PyQt6.QtWidgets import QWidget, QLabel, QHBoxLayout, QGraphicsOpacityEffect
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, pyqtProperty
from PyQt6.QtGui import QFont, QPalette, QColor
from typing import Optional


class ToastWidget(QWidget):
    """Toast消息提示组件"""
    
    def __init__(self, message: str, duration: int = 3000, parent=None):
        super().__init__(parent)
        self.message = message
        self.duration = duration
        
        self.init_ui()
        self.apply_styles()
        
        # 设置窗口属性
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        
        # 淡入动画
        self.fade_in()
        
        # 自动关闭
        QTimer.singleShot(duration, self.fade_out)
    
    def init_ui(self):
        """初始化UI界面"""
        layout = QHBoxLayout()
        layout.setContentsMargins(20, 15, 20, 15)
        
        # 消息标签
        self.message_label = QLabel(self.message)
        self.message_label.setFont(QFont('', 12))
        self.message_label.setWordWrap(True)
        layout.addWidget(self.message_label)
        
        self.setLayout(layout)
        
        # 设置固定宽度
        self.setMinimumWidth(300)
        self.setMaximumWidth(500)
        self.adjustSize()
    
    def fade_in(self):
        """淡入动画"""
        self.effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.effect)
        
        self.animation = QPropertyAnimation(self.effect, b"opacity")
        self.animation.setDuration(300)
        self.animation.setStartValue(0)
        self.animation.setEndValue(1)
        self.animation.start()
    
    def fade_out(self):
        """淡出动画"""
        self.animation = QPropertyAnimation(self.effect, b"opacity")
        self.animation.setDuration(300)
        self.animation.setStartValue(1)
        self.animation.setEndValue(0)
        self.animation.finished.connect(self.close)
        self.animation.start()
    
    def show_at(self, x: int, y: int):
        """在指定位置显示"""
        self.move(x, y)
        self.show()
    
    def apply_styles(self):
        """应用样式"""
        self.setStyleSheet("""
            QWidget {
                background-color: #333;
                color: white;
                border-radius: 8px;
                padding: 10px;
            }
            
            QLabel {
                color: white;
            }
        """)
    
    @staticmethod
    def show(message: str, duration: int = 3000, parent=None, position: str = 'top'):
        """
        显示Toast消息
        
        Args:
            message: 消息内容
            duration: 显示时长（毫秒）
            parent: 父窗口
            position: 位置 ('top', 'center', 'bottom')
        """
        toast = ToastWidget(message, duration, parent)
        
        if parent:
            parent_rect = parent.geometry()
            
            if position == 'top':
                x = parent_rect.x() + (parent_rect.width() - toast.width()) // 2
                y = parent_rect.y() + 50
            elif position == 'center':
                x = parent_rect.x() + (parent_rect.width() - toast.width()) // 2
                y = parent_rect.y() + (parent_rect.height() - toast.height()) // 2
            else:  # bottom
                x = parent_rect.x() + (parent_rect.width() - toast.width()) // 2
                y = parent_rect.y() + parent_rect.height() - toast.height() - 50
            
            toast.show_at(x, y)
        else:
            toast.show()
        
        return toast


class SuccessToast(ToastWidget):
    """成功提示"""
    
    def __init__(self, message: str, duration: int = 3000, parent=None):
        super().__init__(f"✓ {message}", duration, parent)
        self.apply_styles()
    
    def apply_styles(self):
        """应用样式"""
        self.setStyleSheet("""
            QWidget {
                background-color: #4CAF50;
                color: white;
                border-radius: 8px;
                padding: 10px;
            }
            
            QLabel {
                color: white;
                font-weight: bold;
            }
        """)


class ErrorToast(ToastWidget):
    """错误提示"""
    
    def __init__(self, message: str, duration: int = 3000, parent=None):
        super().__init__(f"✗ {message}", duration, parent)
        self.apply_styles()
    
    def apply_styles(self):
        """应用样式"""
        self.setStyleSheet("""
            QWidget {
                background-color: #f44336;
                color: white;
                border-radius: 8px;
                padding: 10px;
            }
            
            QLabel {
                color: white;
                font-weight: bold;
            }
        """)


class WarningToast(ToastWidget):
    """警告提示"""
    
    def __init__(self, message: str, duration: int = 3000, parent=None):
        super().__init__(f"⚠ {message}", duration, parent)
        self.apply_styles()
    
    def apply_styles(self):
        """应用样式"""
        self.setStyleSheet("""
            QWidget {
                background-color: #FF9800;
                color: white;
                border-radius: 8px;
                padding: 10px;
            }
            
            QLabel {
                color: white;
                font-weight: bold;
            }
        """)


class InfoToast(ToastWidget):
    """信息提示"""
    
    def __init__(self, message: str, duration: int = 3000, parent=None):
        super().__init__(f"ℹ {message}", duration, parent)
        self.apply_styles()
    
    def apply_styles(self):
        """应用样式"""
        self.setStyleSheet("""
            QWidget {
                background-color: #2196F3;
                color: white;
                border-radius: 8px;
                padding: 10px;
            }
            
            QLabel {
                color: white;
                font-weight: bold;
            }
        """)