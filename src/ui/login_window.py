"""
登录窗口
用户登录界面
"""

import logging
from typing import Optional
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QFrame, QSpacerItem, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QPalette, QColor


class LoginWindow(QWidget):
    """登录窗口"""
    
    login_successful = pyqtSignal(object)  # 登录成功信号，传递用户对象
    
    def __init__(self, user_service, config: dict = None):
        super().__init__()
        self.user_service = user_service
        self.config = config or {}
        self.current_user = None
        self.logger = logging.getLogger(__name__)
        
        self.init_ui()
        self.apply_styles()
    
    def init_ui(self):
        """初始化UI界面"""
        self.setWindowTitle('知识库搜索系统 - 登录')
        self.setMinimumSize(400, 500)
        
        # 主布局
        layout = QVBoxLayout()
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)
        
        # 标题
        title_label = QLabel('知识库搜索系统')
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(24)
        title_font.setBold(True)
        title_label.setFont(title_font)
        layout.addWidget(title_label)
        
        # 子标题
        subtitle_label = QLabel('请登录以继续')
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle_font = QFont()
        subtitle_font.setPointSize(12)
        subtitle_label.setFont(subtitle_font)
        layout.addWidget(subtitle_label)
        
        # 分隔线
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(separator)
        
        # 表单容器
        form_layout = QVBoxLayout()
        form_layout.setSpacing(15)
        
        # 用户名输入
        username_label = QLabel('用户名')
        username_label.setFont(QFont('', 10))
        form_layout.addWidget(username_label)
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText('请输入用户名')
        self.username_input.setMinimumHeight(40)
        form_layout.addWidget(self.username_input)
        
        # 密码输入
        password_label = QLabel('密码')
        password_label.setFont(QFont('', 10))
        form_layout.addWidget(password_label)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText('请输入密码')
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setMinimumHeight(40)
        form_layout.addWidget(self.password_input)
        
        layout.addLayout(form_layout)
        
        # 登录按钮
        self.login_button = QPushButton('登录')
        self.login_button.setMinimumHeight(45)
        self.login_button.setFont(QFont('', 12, QFont.Weight.Bold))
        self.login_button.clicked.connect(self.handle_login)
        layout.addWidget(self.login_button)
        
        # 弹簧，将内容推向上方
        layout.addSpacerItem(
            QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)
        )
        
        # 提示信息
        hint_label = QLabel('默认管理员账号: admin / admin123')
        hint_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint_label.setStyleSheet('color: #666; font-size: 10px;')
        layout.addWidget(hint_label)
        
        self.setLayout(layout)
        
        # 设置回车键登录
        self.password_input.returnPressed.connect(self.handle_login)
        self.username_input.returnPressed.connect(lambda: self.password_input.setFocus())
    
    def apply_styles(self):
        """应用样式"""
        primary_color = self.config.get('primary_color', '#007ACC')
        secondary_color = self.config.get('secondary_color', '#F0F0F0')
        
        self.setStyleSheet(f"""
            QWidget {{
                background-color: #f5f5f5;
                font-family: Microsoft YaHei, sans-serif;
            }}
            
            QLineEdit {{
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 8px 12px;
                background-color: white;
                font-size: 12px;
            }}
            
            QLineEdit:focus {{
                border: 2px solid {primary_color};
                padding: 7px 11px;
            }}
            
            QPushButton {{
                background-color: {primary_color};
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px;
            }}
            
            QPushButton:hover {{
                background-color: #005a9e;
            }}
            
            QPushButton:pressed {{
                background-color: #004578;
            }}
            
            QLabel {{
                color: #333;
            }}
        """)
    
    def handle_login(self):
        """处理登录"""
        username = self.username_input.text().strip()
        password = self.password_input.text()
        
        if not username:
            QMessageBox.warning(self, '警告', '请输入用户名')
            return
        
        if not password:
            QMessageBox.warning(self, '警告', '请输入密码')
            return
        
        # 显示加载状态
        self.login_button.setEnabled(False)
        self.login_button.setText('登录中...')
        QApplication.instance().processEvents()
        
        try:
            # 验证登录
            user = self.user_service.authenticate(username, password)
            
            if user:
                self.current_user = user
                self.logger.info(f"用户 {username} 登录成功")
                
                # 发送登录成功信号
                self.login_successful.emit(user)
            else:
                QMessageBox.warning(self, '登录失败', '用户名或密码错误')
                self.password_input.clear()
                self.password_input.setFocus()
                
        except Exception as e:
            self.logger.error(f"登录过程出错: {e}")
            QMessageBox.critical(self, '错误', f'登录失败: {str(e)}')
        
        finally:
            self.login_button.setEnabled(True)
            self.login_button.setText('登录')
    
    def get_current_user(self):
        """获取当前登录用户"""
        return self.current_user
    
    def closeEvent(self, event):
        """关闭事件"""
        if self.current_user is None:
            # 用户未登录，允许关闭
            event.accept()
        else:
            # 用户已登录，由主窗口控制关闭
            event.ignore()


# 导入QApplication用于processEvents
from PyQt6.QtWidgets import QApplication