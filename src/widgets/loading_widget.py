"""
加载动画组件
显示加载中的状态
"""

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QProgressBar
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont, QMovie
from typing import Optional


class LoadingWidget(QWidget):
    """加载动画组件"""
    
    def __init__(self, message: str = "加载中...", parent=None):
        super().__init__(parent)
        self.message = message
        
        self.init_ui()
        self.apply_styles()
    
    def init_ui(self):
        """初始化UI界面"""
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # 加载图标（使用文本模拟）
        icon_label = QLabel("⏳")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setStyleSheet('font-size: 48px;')
        layout.addWidget(icon_label)
        
        # 消息标签
        self.message_label = QLabel(self.message)
        self.message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.message_label.setFont(QFont('', 14))
        layout.addWidget(self.message_label)
        
        # 进度条（不确定模式）
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)  # 不确定进度
        self.progress_bar.setMinimumWidth(200)
        layout.addWidget(self.progress_bar)
        
        self.setLayout(layout)
    
    def set_message(self, message: str):
        """设置消息文本"""
        self.message = message
        self.message_label.setText(message)
    
    def apply_styles(self):
        """应用样式"""
        self.setStyleSheet("""
            QWidget {
                background-color: rgba(255, 255, 255, 0.95);
                border-radius: 10px;
            }
            
            QLabel {
                color: #333;
            }
            
            QProgressBar {
                border: 2px solid #ddd;
                border-radius: 5px;
                text-align: center;
                height: 8px;
            }
            
            QProgressBar::chunk {
                background-color: #007ACC;
                border-radius: 3px;
            }
        """)


class LoadingOverlay(QWidget):
    """加载遮罩层"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.init_ui()
        
        # 自动大小调整
        if parent:
            parent.resized.connect(self.update_position)
            self.update_position()
    
    def init_ui(self):
        """初始化UI界面"""
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.loading_widget = LoadingWidget()
        layout.addWidget(self.loading_widget)
        
        self.setLayout(layout)
    
    def update_position(self):
        """更新位置到父窗口中心"""
        if self.parent():
            parent = self.parent()
            self.setGeometry(parent.rect())
    
    def set_message(self, message: str):
        """设置消息"""
        self.loading_widget.set_message(message)
    
    def show(self):
        """显示遮罩层"""
        if self.parent():
            self.setGeometry(self.parent().rect())
        super().show()
    
    def apply_styles(self):
        """应用样式"""
        self.setStyleSheet("""
            QWidget {
                background-color: rgba(0, 0, 0, 0.3);
            }
        """)


# 添加resized信号
from PyQt6.QtCore import QObject, pyqtSignal as signal

class ResizableWidget(QObject):
    """可调整大小的窗口"""
    resized = signal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        if parent:
            parent.installEventFilter(self)
    
    def eventFilter(self, obj, event):
        """事件过滤器"""
        if event.type() == event.Type.Resize:
            self.resized.emit()
        return super().eventFilter(obj, event)