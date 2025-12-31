"""
文档在线查看器
支持PDF、Word等格式的在线查看
"""

import logging
from typing import Optional
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTextEdit, QTabWidget, QWidget, QScrollArea, QFrame,
    QSlider, QComboBox, QToolBar, QSpinBox, QCheckBox
)
from PyQt6.QtCore import Qt, pyqtSignal, QUrl
from PyQt6.QtGui import QFont, QTextDocument, QTextCursor, QAction, QIcon
from PyQt6.QtWebEngineWidgets import QWebEngineView


class DocumentViewer(QDialog):
    """文档在线查看器"""
    
    def __init__(self, document, document_content, parent=None):
        super().__init__(parent)
        self.document = document
        self.document_content = document_content
        self.current_page = 1
        self.total_pages = 1
        self.zoom_level = 100
        self.search_query = ""
        self.search_results = []
        self.current_search_index = 0
        self.target_position = None  # 目标位置
        
        self.init_ui()
        self.apply_styles()
        self.load_document()
    
    def init_ui(self):
        """初始化UI界面"""
        self.setWindowTitle(f'查看 - {self.document.title}')
        self.setMinimumSize(1000, 700)
        
        layout = QVBoxLayout()
        layout.setSpacing(0)
        
        # 工具栏
        self.create_toolbar(layout)
        
        # 主内容区域
        content_layout = QHBoxLayout()
        
        # 左侧：目录导航（如果有）
        self.toc_widget = QWidget()
        self.toc_widget.setFixedWidth(250)
        self.toc_widget.setStyleSheet('background-color: #f5f5f5; border-right: 1px solid #ddd;')
        self.toc_layout = QVBoxLayout()
        self.toc_layout.setContentsMargins(10, 10, 10, 10)
        self.toc_layout.addWidget(QLabel('目录'))
        self.toc_list = QComboBox()
        self.toc_list.currentIndexChanged.connect(self.jump_to_section)
        self.toc_layout.addWidget(self.toc_list)
        self.toc_layout.addStretch()
        self.toc_widget.setLayout(self.toc_layout)
        self.toc_widget.setVisible(False)  # 默认隐藏
        
        content_layout.addWidget(self.toc_widget)
        
        # 右侧：内容显示
        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout()
        self.content_layout.setSpacing(0)
        
        # 创建标签页
        self.tab_widget = QTabWidget()
        
        # 纯文本视图
        self.text_view = QWidget()
        text_layout = QVBoxLayout()
        
        # 搜索框
        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel('查找:'))
        self.search_input = QTextEdit()
        self.search_input.setMaximumHeight(30)
        self.search_input.setPlaceholderText('输入关键词查找...')
        search_layout.addWidget(self.search_input)
        
        self.search_button = QPushButton('查找')
        self.search_button.clicked.connect(self.search_in_document)
        search_layout.addWidget(self.search_button)
        
        self.prev_result_button = QPushButton('上一个')
        self.prev_result_button.clicked.connect(self.prev_search_result)
        self.prev_result_button.setEnabled(False)
        search_layout.addWidget(self.prev_result_button)
        
        self.next_result_button = QPushButton('下一个')
        self.next_result_button.clicked.connect(self.next_search_result)
        self.next_result_button.setEnabled(False)
        search_layout.addWidget(self.next_result_button)
        
        self.search_count_label = QLabel('0/0')
        search_layout.addWidget(self.search_count_label)
        
        text_layout.addLayout(search_layout)
        
        # 文本显示区域
        self.text_display = QTextEdit()
        self.text_display.setReadOnly(True)
        self.text_display.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)
        text_layout.addWidget(self.text_display, 1)
        
        self.text_view.setLayout(text_layout)
        self.tab_widget.addTab(self.text_view, '纯文本')
        
        # 格式化HTML视图
        self.html_view = QWebEngineView()
        self.tab_widget.addTab(self.html_view, '格式化')
        
        # 原始视图
        self.raw_view = QTextEdit()
        self.raw_view.setReadOnly(True)
        self.tab_widget.addTab(self.raw_view, '原始内容')
        
        self.content_layout.addWidget(self.tab_widget)
        self.content_widget.setLayout(self.content_layout)
        
        content_layout.addWidget(self.content_widget, 1)
        
        layout.addLayout(content_layout, 1)
        
        # 状态栏
        self.status_bar = QLabel()
        self.status_bar.setStyleSheet('background-color: #f0f0f0; padding: 5px; border-top: 1px solid #ddd;')
        layout.addWidget(self.status_bar)
        
        self.setLayout(layout)
    
    def create_toolbar(self, layout):
        """创建工具栏"""
        toolbar = QFrame()
        toolbar.setStyleSheet('background-color: white; border-bottom: 1px solid #ddd; padding: 5px;')
        toolbar_layout = QHBoxLayout()
        
        # 缩放控制
        toolbar_layout.addWidget(QLabel('缩放:'))
        self.zoom_combo = QComboBox()
        self.zoom_combo.addItems(['50%', '75%', '100%', '125%', '150%', '200%'])
        self.zoom_combo.setCurrentText('100%')
        self.zoom_combo.currentTextChanged.connect(self.set_zoom)
        toolbar_layout.addWidget(self.zoom_combo)
        
        toolbar_layout.addSpacing(20)
        
        # 页面导航
        toolbar_layout.addWidget(QLabel('跳转:'))
        self.page_spin = QSpinBox()
        self.page_spin.setMinimum(1)
        self.page_spin.valueChanged.connect(self.jump_to_page)
        toolbar_layout.addWidget(self.page_spin)
        
        toolbar_layout.addWidget(QLabel('/'))
        self.total_pages_label = QLabel('1')
        toolbar_layout.addWidget(self.total_pages_label)
        
        toolbar_layout.addSpacing(20)
        
        # 功能按钮
        self.toc_button = QPushButton('目录')
        self.toc_button.setCheckable(True)
        self.toc_button.clicked.connect(self.toggle_toc)
        toolbar_layout.addWidget(self.toc_button)
        
        self.fullscreen_button = QPushButton('全屏')
        self.fullscreen_button.setCheckable(True)
        self.fullscreen_button.clicked.connect(self.toggle_fullscreen)
        toolbar_layout.addWidget(self.fullscreen_button)
        
        toolbar_layout.addStretch()
        
        # 关闭按钮
        close_button = QPushButton('关闭')
        close_button.clicked.connect(self.accept)
        toolbar_layout.addWidget(close_button)
        
        toolbar.setLayout(toolbar_layout)
        layout.addWidget(toolbar)
    
    def load_document(self):
        """加载文档内容"""
        if not self.document_content:
            self.text_display.setPlainText('无内容')
            self.html_view.setHtml('<p>无内容</p>')
            self.raw_view.setPlainText('无内容')
            return
        
        # 加载纯文本
        text = self.document_content.content_text
        self.text_display.setPlainText(text)
        
        # 加载格式化HTML（带位置标记）
        html = self.format_to_html(text)
        self.html_view.setHtml(html)
        
        # 加载原始内容
        self.raw_view.setPlainText(self.document_content.content)
        
        # 计算页数（简单估算）
        lines = text.split('\n')
        self.total_pages = max(1, (len(lines) + 49) // 50)
        self.total_pages_label.setText(str(self.total_pages))
        self.page_spin.setMaximum(self.total_pages)
        
        # 更新状态栏
        self.update_status_bar()
        
        # 生成目录
        self.generate_toc(text)
        
        # 如果有目标位置，跳转到该位置
        if self.target_position:
            self.jump_to_position(self.target_position)
    
    def format_to_html(self, text: str) -> str:
        """将文本格式化为HTML"""
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{
                    font-family: 'Microsoft YaHei', sans-serif;
                    line-height: 1.8;
                    padding: 20px;
                    max-width: 900px;
                    margin: 0 auto;
                    background-color: white;
                }}
                h1, h2, h3, h4, h5, h6 {{
                    color: #333;
                    margin-top: 30px;
                    margin-bottom: 15px;
                }}
                h1 {{ font-size: 28px; border-bottom: 2px solid #007ACC; padding-bottom: 10px; }}
                h2 {{ font-size: 24px; border-left: 4px solid #007ACC; padding-left: 10px; }}
                h3 {{ font-size: 20px; color: #007ACC; }}
                p {{ text-indent: 2em; margin: 10px 0; }}
                table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
                table, th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f5f5f5; font-weight: bold; }}
                code {{ background-color: #f4f4f4; padding: 2px 6px; border-radius: 3px; font-family: monospace; }}
                pre {{ background-color: #f4f4f4; padding: 15px; border-radius: 5px; overflow-x: auto; }}
                blockquote {{ border-left: 4px solid #007ACC; padding-left: 15px; margin: 20px 0; color: #666; }}
                .page-break {{ page-break-after: always; }}
                mark {{ background-color: yellow; }}
            </style>
        </head>
        <body>
        """
        
        # 处理内容
        paragraphs = text.split('\n\n')
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            
            # 检测标题
            if para.startswith('#'):
                level = min(len(para.split()[0]), 6)
                title = para.lstrip('#').strip()
                html += f'<h{level} id="section-{title}">{title}</h{level}>'
            # 检测表格
            elif '|' in para and para.count('|') >= 2:
                html += self.format_table(para)
            # 检测代码块
            elif para.startswith('```'):
                html += f'<pre>{para[3:]}</pre>'
            # 检测引用
            elif para.startswith('>'):
                html += f'<blockquote>{para[1:].strip()}</blockquote>'
            # 普通段落
            else:
                html += f'<p>{para}</p>'
        
        html += '</body></html>'
        return html
    
    def format_table(self, text: str) -> str:
        """格式化表格"""
        rows = [row.strip() for row in text.split('\n') if row.strip()]
        if not rows:
            return ''
        
        html = '<table>'
        for i, row in enumerate(rows):
            cells = [cell.strip() for cell in row.split('|') if cell.strip()]
            if i == 0:
                html += '<tr>' + ''.join(f'<th>{cell}</th>' for cell in cells) + '</tr>'
            else:
                html += '<tr>' + ''.join(f'<td>{cell}</td>' for cell in cells) + '</tr>'
        html += '</table>'
        return html
    
    def generate_toc(self, text: str):
        """生成目录"""
        sections = []
        lines = text.split('\n')
        
        for line in lines:
            if line.strip().startswith('#'):
                level = min(len(line.strip().split()[0]), 6)
                title = line.lstrip('#').strip()
                indent = '  ' * (level - 1)
                sections.append(f"{indent}{title}")
        
        if sections:
            self.toc_list.clear()
            self.toc_list.addItems(sections)
            self.toc_widget.setVisible(True)
    
    def search_in_document(self):
        """在文档中搜索"""
        query = self.search_input.toPlainText().strip()
        if not query:
            return
        
        self.search_query = query
        self.text_display.find(query)
        
        # 计算搜索结果数量
        text = self.text_display.toPlainText()
        count = text.lower().count(query.lower())
        
        self.search_results = list(range(count))
        self.current_search_index = 0
        
        self.search_count_label.setText(f'{count} 个结果')
        self.prev_result_button.setEnabled(count > 0)
        self.next_result_button.setEnabled(count > 0)
    
    def prev_search_result(self):
        """上一个搜索结果"""
        if self.current_search_index > 0:
            self.current_search_index -= 1
            self.text_display.find(self.search_query)
            self.search_count_label.setText(f'{self.current_search_index + 1}/{len(self.search_results)}')
    
    def next_search_result(self):
        """下一个搜索结果"""
        if self.current_search_index < len(self.search_results) - 1:
            self.current_search_index += 1
            self.text_display.find(self.search_query)
            self.search_count_label.setText(f'{self.current_search_index + 1}/{len(self.search_results)}')
    
    def set_zoom(self, zoom_text: str):
        """设置缩放级别"""
        self.zoom_level = int(zoom_text.rstrip('%'))
        font = self.text_display.font()
        font.setPointSize(int(12 * self.zoom_level / 100))
        self.text_display.setFont(font)
    
    def jump_to_page(self, page: int):
        """跳转到指定页"""
        if 1 <= page <= self.total_pages:
            self.current_page = page
            # 简单实现：滚动到对应位置
            cursor = self.text_display.textCursor()
            lines = self.text_display.toPlainText().split('\n')
            target_line = (page - 1) * 50
            if target_line < len(lines):
                cursor.movePosition(QTextCursor.MoveOperation.Start)
                for _ in range(target_line):
                    cursor.movePosition(QTextCursor.MoveOperation.NextBlock)
                self.text_display.setTextCursor(cursor)
                self.text_display.setFocus()
    
    def jump_to_section(self, index: int):
        """跳转到指定章节"""
        # 在HTML视图中跳转
        if index >= 0:
            section_text = self.toc_list.itemText(index).strip()
            self.html_view.setHtml(f"""
                <script>
                    var element = document.getElementById('section-{section_text}');
                    if (element) {{
                        element.scrollIntoView({{behavior: 'smooth'}});
                    }}
                </script>
            """)
    
    def jump_to_position(self, position: str):
        """跳转到指定位置"""
        if not position:
            return
        
        # 切换到纯文本视图
        self.tab_widget.setCurrentIndex(0)
        
        # 在文本中搜索位置
        text = self.text_display.toPlainText()
        
        # 尝试找到位置文本
        if position in text:
            cursor = self.text_display.textCursor()
            cursor.movePosition(QTextCursor.MoveOperation.Start)
            
            # 查找位置
            found = self.text_display.find(position)
            if found:
                # 高亮显示
                cursor = self.text_display.textCursor()
                cursor.select(QTextCursor.SelectionType.WordUnderCursor)
                self.text_display.setTextCursor(cursor)
                
                # 滚动到可见区域
                self.text_display.ensureCursorVisible()
                
                # 显示提示
                self.status_bar.setText(f"已跳转到: {position[:50]}...")
            else:
                self.status_bar.setText("未找到指定位置")
        else:
            # 如果是HTML格式的位置，尝试在HTML视图中跳转
            if '<' in position:
                self.tab_widget.setCurrentIndex(1)  # 切换到HTML视图
                self.html_view.setHtml(f"""
                    <script>
                        // 尝试跳转到指定位置
                        window.scrollTo({{
                            top: 100,
                            behavior: 'smooth'
                        }});
                    </script>
                """)
    
    def set_target_position(self, position: str):
        """设置目标位置"""
        self.target_position = position
    
    def toggle_toc(self):
        """切换目录显示"""
        visible = self.toc_button.isChecked()
        self.toc_widget.setVisible(visible)
    
    def toggle_fullscreen(self):
        """切换全屏"""
        if self.fullscreen_button.isChecked():
            self.showFullScreen()
        else:
            self.showNormal()
    
    def update_status_bar(self):
        """更新状态栏"""
        info = f"文件: {self.document.filename} | 类型: {self.document.file_type.upper()} | 大小: {self.format_file_size(self.document.file_size)}"
        self.status_bar.setText(info)
    
    def format_file_size(self, size_bytes: int) -> str:
        """格式化文件大小"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"
    
    def apply_styles(self):
        """应用样式"""
        self.setStyleSheet("""
            QDialog {
                background-color: #f5f5f5;
                font-family: 'Microsoft YaHei', sans-serif;
            }
            
            QComboBox, QSpinBox {
                border: 1px solid #ddd;
                border-radius: 3px;
                padding: 3px 8px;
                background-color: white;
                min-width: 60px;
            }
            
            QPushButton {
                background-color: #007ACC;
                color: white;
                border: none;
                border-radius: 3px;
                padding: 5px 15px;
                font-size: 12px;
            }
            
            QPushButton:hover {
                background-color: #005a9e;
            }
            
            QPushButton:checked {
                background-color: #004578;
            }
            
            QPushButton:disabled {
                background-color: #ccc;
            }
            
            QTextEdit {
                background-color: white;
                border: 1px solid #ddd;
                font-family: 'Consolas', monospace;
                font-size: 12px;
                line-height: 1.5;
            }
            
            QTabWidget::pane {
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: white;
            }
            
            QTabBar::tab {
                background-color: #f5f5f5;
                padding: 8px 16px;
                border: 1px solid #ddd;
                border-bottom: none;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
            }
            
            QTabBar::tab:selected {
                background-color: white;
                border-bottom: 1px solid white;
            }
        """)