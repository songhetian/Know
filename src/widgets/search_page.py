"""
搜索页面
文档搜索功能页面
"""

import logging
from typing import Optional, List
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton,
    QLabel, QScrollArea, QFrame, QComboBox, QCheckBox,
    QGroupBox, QGridLayout, QMessageBox, QProgressBar
)
from PyQt6.QtCore import Qt, pyqtSignal, QThread
from PyQt6.QtGui import QFont, QTextDocument
from PyQt6.QtWebEngineWidgets import QWebEngineView

from .base_page import BasePage


class SearchPage(BasePage):
    """搜索页面"""
    
    def __init__(self, search_service, document_service, config: dict = None):
        super().__init__(config)
        self.search_service = search_service
        self.document_service = document_service
        self.current_results = []
        self.current_page = 1
        self.per_page = config.get('results_per_page', 20) if config else 20
        
        # 初始化服务
        from src.services import FavoriteService, RatingService
        self.favorite_service = FavoriteService()
        self.rating_service = RatingService()
        
        self.init_ui()
        self.apply_styles()
    
    def init_ui(self):
        """初始化UI界面"""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # 头部
        header = self.create_header('搜索文档', '在所有文档中进行全文搜索')
        layout.addWidget(header)
        
        # 搜索区域
        search_widget = QWidget()
        search_layout = QHBoxLayout()
        search_layout.setSpacing(10)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('输入关键词搜索文档... (Ctrl+Enter 快速搜索)')
        self.search_input.setMinimumHeight(40)
        self.search_input.textChanged.connect(self.on_search_input_changed)
        search_layout.addWidget(self.search_input)
        
        self.search_button = QPushButton('搜索')
        self.search_button.setMinimumWidth(100)
        self.search_button.setMinimumHeight(40)
        self.search_button.clicked.connect(self.perform_search)
        search_layout.addWidget(self.search_button)
        
        # 导出按钮
        self.export_button = QPushButton('导出')
        self.export_button.setMinimumWidth(80)
        self.export_button.setMinimumHeight(40)
        self.export_button.clicked.connect(self.export_results)
        search_layout.addWidget(self.export_button)
        
        search_widget.setLayout(search_layout)
        layout.addWidget(search_widget)
        
        # 快捷键提示
        shortcut_hint = QLabel('快捷键: Ctrl+Enter 搜索 | Ctrl+C 复制 | Ctrl+F 查找 | Esc 清空')
        shortcut_hint.setStyleSheet('color: #999; font-size: 10px;')
        layout.addWidget(shortcut_hint)
        
        # 高级搜索选项（可折叠）
        self.advanced_options = QGroupBox('高级筛选')
        self.advanced_options.setCheckable(True)
        self.advanced_options.setChecked(False)
        
        options_layout = QGridLayout()
        options_layout.setSpacing(10)
        
        # 文件类型筛选
        options_layout.addWidget(QLabel('文件类型:'), 0, 0)
        self.file_type_combo = QComboBox()
        self.file_type_combo.addItem('全部', '')
        self.file_type_combo.addItem('PDF', 'pdf')
        self.file_type_combo.addItem('Word', 'docx')
        self.file_type_combo.addItem('Excel', 'xlsx')
        self.file_type_combo.addItem('PowerPoint', 'pptx')
        self.file_type_combo.addItem('文本', 'txt')
        options_layout.addWidget(self.file_type_combo, 0, 1)
        
        # 标签筛选
        options_layout.addWidget(QLabel('标签:'), 0, 2)
        self.tag_combo = QComboBox()
        self.tag_combo.addItem('全部', '')
        options_layout.addWidget(self.tag_combo, 0, 3)
        
        # 上传者筛选
        options_layout.addWidget(QLabel('上传者:'), 1, 0)
        self.uploader_combo = QComboBox()
        self.uploader_combo.addItem('全部', '')
        options_layout.addWidget(self.uploader_combo, 1, 1)
        
        # 日期范围筛选
        options_layout.addWidget(QLabel('日期范围:'), 1, 2)
        date_layout = QHBoxLayout()
        date_layout.setSpacing(5)
        from PyQt6.QtWidgets import QDateEdit
        from PyQt6.QtCore import QDate
        self.date_from = QDateEdit()
        self.date_from.setCalendarPopup(True)
        self.date_from.setDate(QDate.currentDate().addDays(-30))
        date_layout.addWidget(self.date_from)
        date_layout.addWidget(QLabel('-'))
        self.date_to = QDateEdit()
        self.date_to.setCalendarPopup(True)
        self.date_to.setDate(QDate.currentDate())
        date_layout.addWidget(self.date_to)
        options_layout.addLayout(date_layout, 1, 3)
        
        # 文件大小筛选
        options_layout.addWidget(QLabel('文件大小:'), 2, 0)
        size_layout = QHBoxLayout()
        self.min_size_combo = QComboBox()
        self.min_size_combo.addItem('不限', 0)
        self.min_size_combo.addItem('1MB', 1024*1024)
        self.min_size_combo.addItem('5MB', 5*1024*1024)
        self.min_size_combo.addItem('10MB', 10*1024*1024)
        self.min_size_combo.addItem('50MB', 50*1024*1024)
        size_layout.addWidget(self.min_size_combo)
        size_layout.addWidget(QLabel('-'))
        self.max_size_combo = QComboBox()
        self.max_size_combo.addItem('不限', 0)
        self.max_size_combo.addItem('5MB', 5*1024*1024)
        self.max_size_combo.addItem('10MB', 10*1024*1024)
        self.max_size_combo.addItem('50MB', 50*1024*1024)
        self.max_size_combo.addItem('100MB', 100*1024*1024)
        size_layout.addWidget(self.max_size_combo)
        options_layout.addLayout(size_layout, 2, 1, 1, 3)
        
        # 排序方式
        options_layout.addWidget(QLabel('排序方式:'), 3, 0)
        self.sort_combo = QComboBox()
        self.sort_combo.addItem('上传时间（新-旧）', 'time_desc')
        self.sort_combo.addItem('上传时间（旧-新）', 'time_asc')
        self.sort_combo.addItem('文件大小（大-小）', 'size_desc')
        self.sort_combo.addItem('文件大小（小-大）', 'size_asc')
        self.sort_combo.addItem('下载次数', 'downloads')
        self.sort_combo.addItem('相关度', 'relevance')
        options_layout.addWidget(self.sort_combo, 3, 1)
        
        # 每页显示数量
        options_layout.addWidget(QLabel('每页:'), 3, 2)
        self.per_page_combo = QComboBox()
        self.per_page_combo.addItem('10', 10)
        self.per_page_combo.addItem('20', 20)
        self.per_page_combo.addItem('50', 50)
        self.per_page_combo.addItem('100', 100)
        self.per_page_combo.setCurrentIndex(1)  # 默认20
        self.per_page_combo.currentIndexChanged.connect(self.change_per_page)
        options_layout.addWidget(self.per_page_combo, 3, 3)
        
        self.advanced_options.setLayout(options_layout)
        layout.addWidget(self.advanced_options)
        
        # 搜索结果区域
        self.results_scroll = QScrollArea()
        self.results_scroll.setWidgetResizable(True)
        self.results_scroll.setFrameShape(QFrame.Shape.NoFrame)
        
        self.results_container = QWidget()
        self.results_layout = QVBoxLayout()
        self.results_layout.setSpacing(10)
        self.results_layout.addStretch()
        self.results_container.setLayout(self.results_layout)
        
        self.results_scroll.setWidget(self.results_container)
        layout.addWidget(self.results_scroll, 1)
        
        # 设置快捷键
        self.setup_shortcuts()
        
        # 分页控制
        self.pagination_widget = QWidget()
        pagination_layout = QHBoxLayout()
        pagination_layout.addStretch()
        
        self.prev_button = QPushButton('上一页')
        self.prev_button.setEnabled(False)
        self.prev_button.clicked.connect(self.prev_page)
        pagination_layout.addWidget(self.prev_button)
        
        self.page_label = QLabel('第 1 页')
        pagination_layout.addWidget(self.page_label)
        
        self.next_button = QPushButton('下一页')
        self.next_button.setEnabled(False)
        self.next_button.clicked.connect(self.next_page)
        pagination_layout.addWidget(self.next_button)
        
        pagination_layout.addStretch()
        self.pagination_widget.setLayout(pagination_layout)
        layout.addWidget(self.pagination_widget)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        self.setLayout(layout)
        
        # 连接回车键搜索
        self.search_input.returnPressed.connect(self.perform_search)
        
        # 加载标签
        self.load_tags()
    
    def load_tags(self):
        """加载标签列表"""
        try:
            from src.services import TagService
            tag_service = TagService()
            tags = tag_service.get_all_tags()
            
            self.tag_combo.clear()
            self.tag_combo.addItem('全部', '')
            for tag in tags:
                self.tag_combo.addItem(tag.name, tag.name)
        except Exception as e:
            self.logger.error(f"加载标签失败: {e}")
    
    def perform_search(self):
        """执行搜索"""
        query = self.search_input.text().strip()
        if not query:
            QMessageBox.warning(self, '提示', '请输入搜索关键词')
            return
        
        self.progress_bar.setVisible(True)
        self.search_button.setEnabled(False)
        
        try:
            # 构建筛选条件
            filters = {}
            
            # 文件类型筛选
            file_type = self.file_type_combo.currentData()
            if file_type:
                filters['file_type'] = file_type
            
            # 标签筛选
            tag = self.tag_combo.currentData()
            if tag:
                filters['tags'] = [tag]
            
            # 上传者筛选
            uploader_id = self.uploader_combo.currentData()
            if uploader_id:
                filters['uploader_id'] = uploader_id
            
            # 日期范围筛选
            if self.advanced_options.isChecked():
                from datetime import datetime
                date_from = self.date_from.date().toString('yyyy-MM-dd')
                date_to = self.date_to.date().toString('yyyy-MM-dd')
                filters['date_from'] = date_from
                filters['date_to'] = date_to
                
                # 文件大小筛选
                min_size = self.min_size_combo.currentData()
                if min_size:
                    filters['min_size'] = min_size
                max_size = self.max_size_combo.currentData()
                if max_size:
                    filters['max_size'] = max_size
                
                # 排序方式
                sort_by = self.sort_combo.currentData()
                filters['sort_by'] = sort_by
            
            # 执行搜索
            self.current_page = 1
            results = self.search_service.search(
                query=query,
                user_id=self.current_user.id if self.current_user else None,
                filters=filters,
                page=self.current_page,
                per_page=self.per_page
            )
            
            self.current_results = results
            self.display_results(results)
            
            # 显示搜索统计
            self.show_search_stats(results)
            
        except Exception as e:
            self.logger.error(f"搜索失败: {e}")
            QMessageBox.critical(self, '错误', f'搜索失败: {str(e)}')
        
        finally:
            self.progress_bar.setVisible(False)
            self.search_button.setEnabled(True)
    
    def show_search_stats(self, results: dict):
        """显示搜索统计信息"""
        stats_text = f"找到 {results['total_count']} 个结果"
        if results.get('execution_time'):
            stats_text += f" (耗时 {results['execution_time']:.3f}秒)"
        self.page_label.setText(stats_text)
    
    def display_results(self, results: dict):
        """显示搜索结果"""
        # 清空现有结果
        for i in reversed(range(self.results_layout.count() - 1)):
            item = self.results_layout.itemAt(i)
            if item.widget():
                item.widget().deleteLater()
        
        # 添加搜索统计信息
        self.results_layout.insertWidget(0, self.create_search_stats(results))
        
        if not results['results']:
            empty_state = self.create_empty_state('没有找到匹配的文档')
            self.results_layout.insertWidget(1, empty_state)
            self.page_label.setText('第 1 页')
            self.prev_button.setEnabled(False)
            self.next_button.setEnabled(False)
            return
        
        # 显示结果
        for result in results['results']:
            doc = result['document']
            tags = result.get('tags', [])
            snippet = result.get('snippet', '')
            
            result_widget = self.create_result_item(doc, tags, snippet)
            self.results_layout.insertWidget(self.results_layout.count() - 1, result_widget)
        
        # 更新分页信息
        self.page_label.setText(f"第 {results['page']} / {results['total_pages']} 页")
        self.prev_button.setEnabled(results['page'] > 1)
        self.next_button.setEnabled(results['page'] < results['total_pages'])
    
    def create_search_stats(self, results: dict) -> QWidget:
        """创建搜索统计信息"""
        stats_widget = QWidget()
        stats_layout = QHBoxLayout()
        stats_layout.setContentsMargins(10, 5, 10, 5)
        
        # 结果数量
        count_label = QLabel(f"找到 {results['total_count']} 个结果")
        count_label.setStyleSheet('font-weight: bold; color: #007ACC;')
        stats_layout.addWidget(count_label)
        
        # 执行时间
        if results.get('execution_time'):
            time_label = QLabel(f" | 耗时 {results['execution_time']:.3f}秒")
            time_label.setStyleSheet('color: #666;')
            stats_layout.addWidget(time_label)
        
        # 筛选条件提示
        filters_applied = []
        if self.file_type_combo.currentData():
            filters_applied.append(f"类型: {self.file_type_combo.currentText()}")
        if self.tag_combo.currentData():
            filters_applied.append(f"标签: {self.tag_combo.currentText()}")
        
        if filters_applied:
            filter_label = QLabel(f" | 筛选: {', '.join(filters_applied)}")
            filter_label.setStyleSheet('color: #888;')
            stats_layout.addWidget(filter_label)
        
        stats_layout.addStretch()
        
        stats_widget.setLayout(stats_layout)
        stats_widget.setStyleSheet('background-color: #f0f7ff; border-radius: 3px;')
        return stats_widget
    
    def create_result_item(self, doc: dict, tags: list, snippet: str) -> QWidget:
        """创建搜索结果项"""
        widget = QFrame()
        widget.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #e0e0e0;
                border-radius: 5px;
                padding: 12px;
            }
            QFrame:hover {
                border-color: #007ACC;
                box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        # 第一行：标题、文件类型、文档位置
        header_layout = QHBoxLayout()
        
        # 文档标题（可点击）
        title_button = QPushButton(doc['title'])
        title_button.setStyleSheet("""
            QPushButton {
                text-align: left;
                border: none;
                background: transparent;
                font-size: 14px;
                font-weight: bold;
                color: #007ACC;
                padding: 0;
            }
            QPushButton:hover {
                text-decoration: underline;
            }
        """)
        title_button.clicked.connect(lambda: self.view_document(doc['id']))
        header_layout.addWidget(title_button, 1)
        
        # 文件类型标签
        type_label = QLabel(doc['file_type'].upper())
        type_label.setStyleSheet("""
            background-color: #007ACC;
            color: white;
            padding: 3px 8px;
            border-radius: 3px;
            font-size: 11px;
            font-weight: bold;
        """)
        header_layout.addWidget(type_label)
        
        # 文档位置信息
        location_text = self.get_document_location(doc)
        if location_text:
            location_label = QLabel(location_text)
            location_label.setStyleSheet('color: #888; font-size: 11px;')
            header_layout.addWidget(location_label)
        
        layout.addLayout(header_layout)
        
        # 第二行：文件信息
        info_layout = QHBoxLayout()
        
        filename_label = QLabel(f"📄 {doc['filename']}")
        filename_label.setStyleSheet('color: #666; font-size: 12px;')
        info_layout.addWidget(filename_label)
        
        info_layout.addWidget(QLabel(' | '))
        
        size_label = QLabel(f"{self.format_file_size(doc['file_size'])}")
        size_label.setStyleSheet('color: #999; font-size: 11px;')
        info_layout.addWidget(size_label)
        
        info_layout.addWidget(QLabel(' | '))
        
        upload_time = doc.get('upload_time', '')
        if upload_time:
            time_label = QLabel(f"上传于 {upload_time}")
            time_label.setStyleSheet('color: #999; font-size: 11px;')
            info_layout.addWidget(time_label)
        
        info_layout.addStretch()
        
        # 标签
        if tags:
            for tag in tags[:5]:  # 最多显示5个标签
                tag_label = QLabel(f" #{tag['name']}")
                tag_label.setStyleSheet(f"""
                    background-color: {tag.get('color', '#666')};
                    color: white;
                    padding: 2px 8px;
                    border-radius: 10px;
                    font-size: 10px;
                    margin-right: 3px;
                """)
                info_layout.addWidget(tag_label)
        
        layout.addLayout(info_layout)
        
        # 第三行：内容展示（多行）
        if snippet:
            content_widget = QWidget()
            content_layout = QVBoxLayout()
            content_layout.setContentsMargins(0, 5, 0, 5)
            content_layout.setSpacing(5)
            
            # 分割线
            separator = QFrame()
            separator.setFrameShape(QFrame.Shape.HLine)
            separator.setStyleSheet('background-color: #e0e0e0;')
            content_layout.addWidget(separator)
            
            # 内容标题和复制按钮
            content_header_layout = QHBoxLayout()
            content_header_label = QLabel('📖 匹配内容')
            content_header_label.setStyleSheet('color: #007ACC; font-weight: bold; font-size: 12px;')
            content_header_layout.addWidget(content_header_label)
            
            content_header_layout.addStretch()
            
            # 复制内容按钮
            copy_content_button = QPushButton('📋 复制内容')
            copy_content_button.setStyleSheet("""
                QPushButton {
                    background-color: #f0f0f0;
                    color: #666;
                    border: 1px solid #ddd;
                    border-radius: 3px;
                    padding: 2px 10px;
                    font-size: 10px;
                }
                QPushButton:hover {
                    background-color: #e0e0e0;
                    color: #007ACC;
                }
            """)
            copy_content_button.clicked.connect(lambda: self.copy_result_content(doc, tags, snippet))
            content_header_layout.addWidget(copy_content_button)
            
            # 收藏按钮
            favorite_button = QPushButton('⭐ 收藏')
            favorite_button.setStyleSheet("""
                QPushButton {
                    background-color: #f0f0f0;
                    color: #666;
                    border: 1px solid #ddd;
                    border-radius: 3px;
                    padding: 2px 10px;
                    font-size: 10px;
                }
                QPushButton:hover {
                    background-color: #fff4e6;
                    color: #ff9800;
                }
            """)
            favorite_button.clicked.connect(lambda: self.toggle_favorite(doc, tags, snippet))
            content_header_layout.addWidget(favorite_button)
            
            content_layout.addLayout(content_header_layout)
            
            # 内容显示区域（可点击复制）
            content_label = QLabel()
            content_label.setTextFormat(Qt.TextFormat.RichText)
            content_label.setText(snippet)
            content_label.setWordWrap(True)
            content_label.setStyleSheet("""
                color: #333;
                font-size: 13px;
                line-height: 1.6;
                padding: 8px;
                background-color: #f9f9f9;
                border-left: 3px solid #007ACC;
                border-radius: 3px;
            """)
            content_label.setOpenExternalLinks(False)
            content_label.linkActivated.connect(lambda link: self.jump_to_content(doc['id'], link))
            content_label.setCursor(Qt.CursorShape.PointingHandCursor)
            content_label.setToolTip('点击复制内容')
            content_label.mousePressEvent = lambda event: self.copy_result_content(doc, tags, snippet)
            content_layout.addWidget(content_label)
            
            content_widget.setLayout(content_layout)
            layout.addWidget(content_widget)
        
        # 第四行：操作按钮
        button_layout = QHBoxLayout()
        
        # 评分按钮
        rate_button = QPushButton('⭐ 评分')
        rate_button.setStyleSheet("""
            QPushButton {
                background-color: #007ACC;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 6px 15px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #005a9e;
            }
        """)
        rate_button.clicked.connect(lambda: self.rate_document(doc))
        button_layout.addWidget(rate_button)
        
        # 复制完整结果按钮
        copy_full_button = QPushButton('📋 复制完整结果')
        copy_full_button.setStyleSheet("""
            QPushButton {
                background-color: #007ACC;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 6px 15px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #005a9e;
            }
        """)
        copy_full_button.clicked.connect(lambda: self.copy_full_result(doc, tags, snippet))
        button_layout.addWidget(copy_full_button)
        
        # 跳转到文档按钮
        jump_button = QPushButton('📍 跳转到文档')
        jump_button.setStyleSheet("""
            QPushButton {
                background-color: #007ACC;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 6px 15px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #005a9e;
            }
        """)
        jump_button.clicked.connect(lambda: self.view_document_with_position(doc['id'], snippet))
        button_layout.addWidget(jump_button)
        
        # 查看完整文档按钮
        view_button = QPushButton('📄 查看完整文档')
        view_button.setStyleSheet("""
            QPushButton {
                background-color: #f0f0f0;
                color: #333;
                border: 1px solid #ccc;
                border-radius: 4px;
                padding: 6px 15px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #e0e0e0;
            }
        """)
        view_button.clicked.connect(lambda: self.view_document(doc['id']))
        button_layout.addWidget(view_button)
        
        button_layout.addStretch()
        
        # 下载按钮
        from PyQt6.QtWidgets import QFileDialog
        download_button = QPushButton('⬇️ 下载')
        download_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #666;
                border: 1px solid #ddd;
                border-radius: 4px;
                padding: 6px 15px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #f5f5f5;
                color: #007ACC;
            }
        """)
        download_button.clicked.connect(lambda: self.download_document(doc))
        button_layout.addWidget(download_button)
        
        layout.addLayout(button_layout)
        
        widget.setLayout(layout)
        return widget
    
    def copy_result_content(self, doc: dict, tags: list, snippet: str):
        """复制结果内容"""
        # 提取纯文本内容（去除HTML标签）
        import re
        plain_text = re.sub(r'<[^>]+>', '', snippet)
        plain_text = plain_text.strip()
        
        from src.utils.clipboard_utils import ClipboardUtils
        ClipboardUtils.copy_text(plain_text)
    
    def copy_full_result(self, doc: dict, tags: list, snippet: str):
        """复制完整结果"""
        # 提取纯文本内容
        import re
        plain_snippet = re.sub(r'<[^>]+>', '', snippet)
        plain_snippet = plain_snippet.strip()
        
        # 构建完整文本
        full_text = f"""标题: {doc['title']}
文件名: {doc['filename']}
类型: {doc['file_type'].upper()}
大小: {self.format_file_size(doc['file_size'])}

"""
        
        # 添加标签
        if tags:
            tag_names = [tag['name'] for tag in tags]
            full_text += f"标签: {', '.join(tag_names)}\n\n"
        
        # 添加内容
        full_text += f"内容:\n{plain_snippet}"
        
        from src.utils.clipboard_utils import ClipboardUtils
        ClipboardUtils.copy_text(full_text)
    
    def toggle_favorite(self, doc: dict, tags: list, snippet: str):
        """切换收藏状态"""
        try:
            if not self.current_user:
                QMessageBox.warning(self, '提示', '请先登录')
                return
            
            # 提取纯文本内容
            import re
            plain_snippet = re.sub(r'<[^>]+>', '', snippet)
            plain_snippet = plain_snippet.strip()
            
            # 检查是否已收藏
            is_favorited = self.favorite_service.is_favorited(
                self.current_user.id,
                doc['id']
            )
            
            if is_favorited:
                # 取消收藏
                result = self.favorite_service.remove_favorite(
                    self.current_user.id,
                    doc['id']
                )
                if result:
                    from .toast import Toast
                    Toast.show(self, '已取消收藏', Toast.SUCCESS)
            else:
                # 添加收藏
                result = self.favorite_service.add_favorite(
                    user_id=self.current_user.id,
                    document_id=doc['id'],
                    snippet=plain_snippet[:500] if len(plain_snippet) > 500 else plain_snippet,
                    category='常用'
                )
                if result:
                    from .toast import Toast
                    Toast.show(self, '已添加到收藏', Toast.SUCCESS)
            
        except Exception as e:
            self.logger.error(f"切换收藏失败: {e}")
            QMessageBox.critical(self, '错误', f'操作失败: {str(e)}')
    
    def rate_document(self, doc: dict):
        """对文档评分"""
        try:
            if not self.current_user:
                QMessageBox.warning(self, '提示', '请先登录')
                return
            
            from PyQt6.QtWidgets import QInputDialog
            
            # 显示评分对话框
            rating, ok = QInputDialog.getInt(
                self,
                '评分',
                f'请为文档 "{doc["title"]}" 评分\n\n1星 - 很差\n5星 - 很好',
                value=3,
                min=1,
                max=5,
                step=1
            )
            
            if ok:
                # 保存评分
                result = self.rating_service.rate_document(
                    user_id=self.current_user.id,
                    document_id=doc['id'],
                    rating=rating
                )
                
                if result:
                    from .toast import Toast
                    Toast.show(self, f'评分成功: {rating} 星', Toast.SUCCESS)
                else:
                    from .toast import Toast
                    Toast.show(self, '评分失败', Toast.ERROR)
            
        except Exception as e:
            self.logger.error(f"评分失败: {e}")
            QMessageBox.critical(self, '错误', f'评分失败: {str(e)}')
    
    def get_document_location(self, doc: dict) -> str:
        """获取文档位置信息"""
        # 这里可以根据需要返回文档的章节、页码等信息
        # 目前返回一个简单的位置标识
        return f"文档 #{doc['id']}"
    
    def format_file_size(self, size_bytes: int) -> str:
        """格式化文件大小"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"
    
    def jump_to_content(self, doc_id: int, position: str):
        """跳转到文档中的指定位置"""
        self.view_document_with_position(doc_id, position)
    
    def view_document_with_position(self, doc_id: int, position: str):
        """查看文档并跳转到指定位置"""
        try:
            doc = self.document_service.get_document_by_id(doc_id)
            if doc:
                content = self.document_service.get_document_content(doc_id)
                
                # 使用文档查看器并传递位置信息
                from .document_viewer import DocumentViewer
                viewer = DocumentViewer(doc, content, self)
                viewer.jump_to_position(position)
                viewer.exec()
            else:
                QMessageBox.warning(self, '提示', '文档不存在')
        except Exception as e:
            self.logger.error(f"查看文档失败: {e}")
            QMessageBox.critical(self, '错误', f'查看文档失败: {str(e)}')
    
    def download_document(self, doc: dict):
        """下载文档"""
        try:
            default_path = Path(doc['filename']).name
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                '保存文件',
                default_path,
                f'{doc["file_type"]} files (*.{doc["file_type"]})'
            )
            
            if file_path:
                from src.utils.file_utils import FileUtils
                FileUtils.copy_file(doc['file_path'], file_path)
                self.document_service.increment_download_count(doc['id'])
                from .toast import Toast
                Toast.show(self, '文件下载成功', Toast.SUCCESS)
        except Exception as e:
            self.logger.error(f"下载文档失败: {e}")
            QMessageBox.critical(self, '错误', f'下载文档失败: {str(e)}')
    
    def view_document(self, doc_id: int):
        """查看文档详情"""
        try:
            doc = self.document_service.get_document_by_id(doc_id)
            if doc:
                content = self.document_service.get_document_content(doc_id)
                
                # 使用文档查看器
                from .document_viewer import DocumentViewer
                viewer = DocumentViewer(doc, content, self)
                viewer.exec()
            else:
                QMessageBox.warning(self, '提示', '文档不存在')
        except Exception as e:
            self.logger.error(f"查看文档失败: {e}")
            QMessageBox.critical(self, '错误', f'查看文档失败: {str(e)}')
    
    def change_per_page(self):
        """改变每页显示数量"""
        self.per_page = self.per_page_combo.currentData()
        if self.search_input.text().strip():
            self.perform_search()
    
    def get_uploaders(self):
        """获取上传者列表"""
        try:
            uploaders = self.document_service.get_all_uploaders()
            self.uploader_combo.clear()
            self.uploader_combo.addItem('全部', '')
            for uploader in uploaders:
                self.uploader_combo.addItem(uploader['username'], uploader['id'])
        except Exception as e:
            self.logger.error(f"获取上传者列表失败: {e}")
    
    def setup_shortcuts(self):
        """设置快捷键"""
        from PyQt6.QtGui import QKeySequence, QShortcut
        from PyQt6.QtCore import Qt
        
        # Ctrl+Enter: 执行搜索
        search_shortcut = QShortcut(QKeySequence('Ctrl+Return'), self)
        search_shortcut.activated.connect(self.perform_search)
        
        # Ctrl+F: 聚焦搜索框
        focus_shortcut = QShortcut(QKeySequence('Ctrl+F'), self)
        focus_shortcut.activated.connect(lambda: self.search_input.setFocus())
        
        # Esc: 清空搜索
        clear_shortcut = QShortcut(QKeySequence('Esc'), self)
        clear_shortcut.activated.connect(self.clear_search)
        
        # F5: 刷新
        refresh_shortcut = QShortcut(QKeySequence('F5'), self)
        refresh_shortcut.activated.connect(self.refresh)
    
    def clear_search(self):
        """清空搜索"""
        self.search_input.clear()
        self.results_layout.clear()
        self.results_layout.addStretch()
    
    def on_search_input_changed(self, text: str):
        """搜索输入框内容变化时触发"""
        if len(text) >= 2:  # 输入至少2个字符才显示推荐
            self.show_suggestions(text)
        else:
            self.hide_suggestions()
    
    def show_suggestions(self, text: str):
        """显示搜索建议"""
        try:
            suggestions = self.search_service.get_smart_suggestions(
                query=text,
                user_id=self.current_user.id if self.current_user else None,
                limit=5
            )
            
            if suggestions:
                # 显示建议列表
                suggestion_text = "推荐: " + " | ".join([s['text'] for s in suggestions[:3]])
                # 这里可以显示在搜索框下方
                pass
        except Exception as e:
            self.logger.error(f"获取搜索建议失败: {e}")
    
    def hide_suggestions(self):
        """隐藏搜索建议"""
        pass
    
    def prev_page(self):
        """上一页"""
        if self.current_page > 1:
            self.current_page -= 1
            self.load_page()
    
    def next_page(self):
        """下一页"""
        if self.current_page < self.current_results['total_pages']:
            self.current_page += 1
            self.load_page()
    
    def load_page(self):
        """加载指定页"""
        query = self.search_input.text().strip()
        if not query:
            return
        
        try:
            filters = {}
            file_type = self.file_type_combo.currentData()
            if file_type:
                filters['file_type'] = file_type
            
            tag = self.tag_combo.currentData()
            if tag:
                filters['tags'] = [tag]
            
            results = self.search_service.search(
                query=query,
                user_id=self.current_user.id if self.current_user else None,
                filters=filters,
                page=self.current_page,
                per_page=self.per_page
            )
            
            self.current_results = results
            self.display_results(results)
            
        except Exception as e:
            self.logger.error(f"加载页面失败: {e}")
            QMessageBox.critical(self, '错误', f'加载页面失败: {str(e)}')
    
    def refresh(self):
        """刷新页面"""
        self.load_tags()
        self.get_uploaders()
    
    def export_results(self):
        """导出搜索结果"""
        if not self.current_results or not self.current_results['results']:
            QMessageBox.warning(self, '提示', '没有可导出的搜索结果')
            return
        
        from PyQt6.QtWidgets import QFileDialog
        import csv
        from datetime import datetime
        
        # 选择保存位置
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            '导出搜索结果',
            f'search_results_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv',
            'CSV文件 (*.csv);;文本文件 (*.txt)'
        )
        
        if not file_path:
            return
        
        try:
            if file_path.endswith('.csv'):
                # 导出为CSV
                with open(file_path, 'w', newline='', encoding='utf-8-sig') as f:
                    writer = csv.writer(f)
                    # 写入表头
                    writer.writerow(['标题', '文件名', '类型', '大小', '上传时间', '标签', '摘要'])
                    
                    # 写入数据
                    for result in self.current_results['results']:
                        doc = result['document']
                        tags = ', '.join([t['name'] for t in result.get('tags', [])])
                        snippet = result.get('snippet', '').replace('<mark>', '').replace('</mark>', '')[:200]
                        
                        writer.writerow([
                            doc['title'],
                            doc['filename'],
                            doc['file_type'],
                            doc['file_size'],
                            doc['upload_time'],
                            tags,
                            snippet
                        ])
            else:
                # 导出为TXT
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(f"搜索结果导出\n")
                    f.write(f"导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write(f"搜索关键词: {self.search_input.text()}\n")
                    f.write(f"结果数量: {self.current_results['total_count']}\n")
                    f.write("=" * 80 + "\n\n")
                    
                    for i, result in enumerate(self.current_results['results'], 1):
                        doc = result['document']
                        tags = ', '.join([t['name'] for t in result.get('tags', [])])
                        snippet = result.get('snippet', '').replace('<mark>', '').replace('</mark>', '')
                        
                        f.write(f"[{i}] {doc['title']}\n")
                        f.write(f"    文件名: {doc['filename']}\n")
                        f.write(f"    类型: {doc['file_type']}\n")
                        f.write(f"    大小: {doc['file_size']} 字节\n")
                        f.write(f"    上传时间: {doc['upload_time']}\n")
                        f.write(f"    标签: {tags}\n")
                        f.write(f"    摘要: {snippet}\n")
                        f.write("-" * 80 + "\n\n")
            
            QMessageBox.information(self, '成功', f'搜索结果已导出到: {file_path}')
            
        except Exception as e:
            self.logger.error(f"导出搜索结果失败: {e}")
            QMessageBox.critical(self, '错误', f'导出搜索结果失败: {str(e)}')
    
    def apply_styles(self):
        """应用样式"""
        self.setStyleSheet("""
            QLineEdit {
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 8px 12px;
                background-color: white;
                font-size: 13px;
            }
            
            QLineEdit:focus {
                border: 2px solid #007ACC;
                padding: 7px 11px;
            }
            
            QPushButton {
                background-color: #007ACC;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 16px;
                font-size: 13px;
            }
            
            QPushButton:hover {
                background-color: #005a9e;
            }
            
            QPushButton:disabled {
                background-color: #ccc;
            }
            
            QGroupBox {
                border: 1px solid #ddd;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
                font-weight: bold;
            }
            
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)


# 导入QApplication
from PyQt6.QtWidgets import QApplication