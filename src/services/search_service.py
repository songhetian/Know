"""
搜索服务
处理全文搜索相关的业务逻辑
"""

import logging
import json
import time
from typing import List, Dict, Any, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_

from src.models import Document, DocumentContent, SearchHistory, DocumentTag, Tag, User
from src.utils.cache_utils import search_cache
from .base_service import BaseService


class SearchService(BaseService):
    """搜索服务类"""
    
    def __init__(self, enable_history: bool = True):
        super().__init__()
        self.enable_history = enable_history
        self.snippet_length = 200
        self.cache_enabled = True  # 启用缓存
    
    def search(self, query: str, user_id: int, filters: Dict[str, Any] = None, 
               page: int = 1, per_page: int = 20) -> Dict[str, Any]:
        """
        执行全文搜索
        
        Args:
            query: 搜索关键词
            user_id: 用户ID（用于记录搜索历史）
            filters: 筛选条件
            page: 页码
            per_page: 每页数量
            
        Returns:
            搜索结果字典
        """
        start_time = time.time()
        results = []
        total_count = 0
        
        # 生成缓存键
        cache_key = search_cache.generate_key(query, user_id, filters, page, per_page)
        
        # 尝试从缓存获取结果
        if self.cache_enabled:
            cached_result = search_cache.get(cache_key)
            if cached_result:
                self.log_info(f"从缓存获取搜索结果: {query}")
                return cached_result
        
        try:
            with db_manager.get_session() as session:
                # 构建基础查询
                query_builder = session.query(
                    Document,
                    DocumentContent,
                    func.score() if hasattr(func, 'score') else None
                ).join(
                    DocumentContent,
                    Document.id == DocumentContent.document_id
                ).filter(
                    Document.is_deleted == False
                )
                
                # 部门权限过滤
                if user_id:
                    # 获取用户所属部门
                    user = session.query(User).filter(User.id == user_id).first()
                    if user and user.department_id:
                        # 搜索公开文档或本部门文档
                        query_builder = query_builder.filter(
                            or_(
                                Document.is_public == True,
                                Document.department_id == user.department_id
                            )
                        )
                    else:
                        # 没有部门的用户只能搜索公开文档
                        query_builder = query_builder.filter(Document.is_public == True)
                
                # 全文搜索条件
                if query:
                    # 使用MySQL的FULLTEXT搜索
                    search_condition = func.match(
                        DocumentContent.content_text, query
                    ).label('relevance')
                    query_builder = query_builder.filter(
                        or_(
                            DocumentContent.content_text.contains(query),
                            Document.title.contains(query),
                            Document.filename.contains(query)
                        )
                    )
                
                # 应用筛选条件
                if filters:
                    # 文件类型筛选
                    if filters.get('file_type'):
                        query_builder = query_builder.filter(
                            Document.file_type == filters['file_type']
                        )
                    
                    # 标签筛选
                    if filters.get('tags'):
                        query_builder = query_builder.join(
                            DocumentTag, Document.id == DocumentTag.document_id
                        ).join(
                            Tag, DocumentTag.tag_id == Tag.id
                        ).filter(
                            Tag.name.in_(filters['tags'])
                        )
                    
                    # 上传者筛选
                    if filters.get('uploader_id'):
                        query_builder = query_builder.filter(
                            Document.uploaded_by == filters['uploader_id']
                        )
                    
                    # 日期范围筛选
                    if filters.get('date_from'):
                        query_builder = query_builder.filter(
                            Document.upload_time >= datetime.fromisoformat(filters['date_from'])
                        )
                    
                    if filters.get('date_to'):
                        query_builder = query_builder.filter(
                            Document.upload_time <= datetime.fromisoformat(filters['date_to'])
                        )
                    
                    # 文件大小筛选
                    if filters.get('min_size'):
                        query_builder = query_builder.filter(
                            Document.file_size >= filters['min_size']
                        )
                    
                    if filters.get('max_size'):
                        query_builder = query_builder.filter(
                            Document.file_size <= filters['max_size']
                        )
                
                # 获取总数
                total_count = query_builder.count()
                
                # 分页查询
                offset = (page - 1) * per_page
                documents = query_builder.order_by(
                    Document.upload_time.desc()
                ).limit(per_page).offset(offset).all()
                
                # 处理结果
                for doc_tuple in documents:
                    document = doc_tuple[0]
                    content = doc_tuple[1]
                    
                    # 获取标签
                    tag_query = session.query(Tag).join(
                        DocumentTag, Tag.id == DocumentTag.tag_id
                    ).filter(
                        DocumentTag.document_id == document.id
                    ).all()
                    tags = [tag.to_dict() for tag in tag_query]
                    
                    # 生成摘要（高亮关键词）
                    snippet = self._generate_snippet(content.content_text, query)
                    
                    results.append({
                        'document': document.to_dict(include_tags=False),
                        'tags': tags,
                        'snippet': snippet
                    })
                
                # 记录搜索历史
                if self.enable_history and query:
                    self._save_search_history(
                        session, user_id, query, len(results), 
                        time.time() - start_time, filters
                    )
                
                execution_time = time.time() - start_time
                
                result = {
                    'results': results,
                    'total_count': total_count,
                    'page': page,
                    'per_page': per_page,
                    'total_pages': (total_count + per_page - 1) // per_page,
                    'execution_time': execution_time
                }
                
                # 缓存结果
                if self.cache_enabled and query:
                    search_cache.set(cache_key, result)
                
                return result
                
        except Exception as e:
            self.log_error(e, "搜索失败")
            return {
                'results': [],
                'total_count': 0,
                'page': page,
                'per_page': per_page,
                'total_pages': 0,
                'execution_time': time.time() - start_time,
                'error': str(e)
            }
    
    def _generate_snippet(self, content: str, query: str) -> str:
        """
        生成搜索结果摘要（带位置信息）
        
        Args:
            content: 文档内容
            query: 搜索关键词
            
        Returns:
            摘要文本（HTML格式，包含高亮和位置信息）
        """
        if not query:
            return self._format_snippet(content[:self.snippet_length], None)
        
        # 查找关键词首次出现的位置
        query_lower = query.lower()
        content_lower = content.lower()
        pos = content_lower.find(query_lower)
        
        if pos == -1:
            return self._format_snippet(content[:self.snippet_length], None)
        
        # 计算摘要的起始位置
        start = max(0, pos - self.snippet_length // 2)
        end = min(len(content), start + self.snippet_length)
        
        snippet = content[start:end]
        
        # 提取匹配位置的文本（用于跳转）
        matched_text = content[pos:pos + len(query)]
        
        # 添加省略号
        if start > 0:
            snippet = '...' + snippet
        if end < len(content):
            snippet = snippet + '...'
        
        # 高亮关键词（HTML格式）
        snippet_html = snippet.replace(
            query, 
            f'<mark style="background-color: #ffeb3b; padding: 2px 4px; border-radius: 2px;">{query}</mark>'
        )
        snippet_html = snippet_html.replace(
            query.capitalize(),
            f'<mark style="background-color: #ffeb3b; padding: 2px 4px; border-radius: 2px;">{query.capitalize()}</mark>'
        )
        snippet_html = snippet_html.replace(
            query.upper(),
            f'<mark style="background-color: #ffeb3b; padding: 2px 4px; border-radius: 2px;">{query.upper()}</mark>'
        )
        
        # 添加跳转链接
        position_link = f'<a href="pos:{pos}" style="color: #007ACC; text-decoration: underline;">📍 位置 {pos}</a>'
        
        return f'''
        <div style="margin-bottom: 10px;">
            <div style="margin-bottom: 8px; color: #888; font-size: 11px;">{position_link}</div>
            <div style="line-height: 1.8;">{snippet_html}</div>
        </div>
        '''
    
    def _format_snippet(self, snippet: str, position: int = None) -> str:
        """格式化摘要为HTML"""
        if position is not None:
            position_link = f'<a href="pos:{position}" style="color: #007ACC; text-decoration: underline;">📍 位置 {position}</a>'
            return f'''
            <div style="margin-bottom: 10px;">
                <div style="margin-bottom: 8px; color: #888; font-size: 11px;">{position_link}</div>
                <div style="line-height: 1.8;">{snippet}</div>
            </div>
            '''
        return f'<div style="line-height: 1.8;">{snippet}</div>'
    
    def _save_search_history(self, session: Session, user_id: int, query: str, 
                             results_count: int, execution_time: float, 
                             filters: Dict[str, Any] = None) -> None:
        """保存搜索历史"""
        try:
            history = SearchHistory(
                user_id=user_id,
                query_text=query,
                results_count=results_count,
                execution_time=round(execution_time * 1000, 3),  # 转换为毫秒
                filters_used=json.dumps(filters) if filters else None
            )
            
            session.add(history)
            session.commit()
            
        except Exception as e:
            self.log_error(e, "保存搜索历史失败")
    
    def get_search_history(self, user_id: int, limit: int = 50) -> List[SearchHistory]:
        """
        获取用户的搜索历史
        
        Args:
            user_id: 用户ID
            limit: 返回数量限制
            
        Returns:
            搜索历史列表
        """
        with db_manager.get_session() as session:
            return session.query(SearchHistory).filter(
                SearchHistory.user_id == user_id
            ).order_by(
                SearchHistory.search_time.desc()
            ).limit(limit).all()
    
    def get_popular_searches(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        获取热门搜索
        
        Args:
            limit: 返回数量限制
            
        Returns:
            热门搜索列表
        """
        with db_manager.get_session() as session:
            results = session.query(
                SearchHistory.query_text,
                func.count(SearchHistory.id).label('count')
            ).group_by(
                SearchHistory.query_text
            ).order_by(
                func.count(SearchHistory.id).desc()
            ).limit(limit).all()
            
            return [{'query': r[0], 'count': r[1]} for r in results]
    
    def clear_search_history(self, user_id: int) -> bool:
        """
        清除用户的搜索历史
        
        Args:
            user_id: 用户ID
            
        Returns:
            是否清除成功
        """
        try:
            with db_manager.get_session() as session:
                session.query(SearchHistory).filter(
                    SearchHistory.user_id == user_id
                ).delete()
                session.commit()
                
                self.log_info(f"用户 {user_id} 的搜索历史已清除")
                return True
                
        except Exception as e:
            self.log_error(e, f"清除用户 {user_id} 搜索历史失败")
            return False
    
    def get_related_documents(self, document_id: int, limit: int = 5) -> List[Document]:
        """
        获取相关文档推荐
        
        Args:
            document_id: 文档ID
            limit: 返回数量限制
            
        Returns:
            相关文档列表
        """
        try:
            with db_manager.get_session() as session:
                # 获取当前文档
                current_doc = session.query(Document).filter(
                    Document.id == document_id
                ).first()
                
                if not current_doc:
                    return []
                
                # 获取当前文档的标签
                doc_tags = session.query(DocumentTag).filter(
                    DocumentTag.document_id == document_id
                ).all()
                tag_ids = [dt.tag_id for dt in doc_tags]
                
                # 查找具有相同标签的其他文档
                if tag_ids:
                    related = session.query(Document).join(
                        DocumentTag, Document.id == DocumentTag.document_id
                    ).filter(
                        DocumentTag.tag_id.in_(tag_ids),
                        Document.id != document_id,
                        Document.is_deleted == False
                    ).distinct().limit(limit * 2).all()
                    
                    # 按共同标签数量排序
                    from collections import Counter
                    doc_counter = Counter([d.id for d in related])
                    sorted_docs = sorted(
                        related, 
                        key=lambda x: doc_counter[x.id], 
                        reverse=True
                    )
                    
                    return sorted_docs[:limit]
                else:
                    # 如果没有标签，根据文档类型和上传时间推荐
                    return session.query(Document).filter(
                        Document.id != document_id,
                        Document.file_type == current_doc.file_type,
                        Document.is_deleted == False
                    ).order_by(
                        Document.upload_time.desc()
                    ).limit(limit).all()
                    
        except Exception as e:
            self.log_error(e, f"获取相关文档失败: {e}")
            return []
    
    def get_smart_suggestions(self, query: str, user_id: int = None, limit: int = 10) -> List[Dict[str, Any]]:
        """
        获取智能搜索建议
        
        Args:
            query: 输入的查询
            user_id: 用户ID
            limit: 返回数量限制
            
        Returns:
            建议列表
        """
        suggestions = []
        
        # 1. 从搜索历史中获取建议
        if user_id:
            history_suggestions = self.get_search_history(user_id, limit=5)
            for h in history_suggestions:
                if query.lower() in h.query_text.lower():
                    suggestions.append({
                        'type': 'history',
                        'text': h.query_text,
                        'count': h.results_count
                    })
        
        # 2. 从文档标题中获取建议
        with db_manager.get_session() as session:
            title_suggestions = session.query(Document.title).filter(
                Document.title.contains(query),
                Document.is_deleted == False
            ).limit(limit).all()
            
            for t in title_suggestions:
                suggestions.append({
                    'type': 'document',
                    'text': t[0]
                })
        
        # 3. 从标签中获取建议
        with db_manager.get_session() as session:
            tag_suggestions = session.query(Tag.name).filter(
                Tag.name.contains(query)
            ).limit(limit).all()
            
            for t in tag_suggestions:
                suggestions.append({
                    'type': 'tag',
                    'text': t[0]
                })
        
        # 去重并限制数量
        seen = set()
        unique_suggestions = []
        for s in suggestions:
            if s['text'] not in seen:
                seen.add(s['text'])
                unique_suggestions.append(s)
                if len(unique_suggestions) >= limit:
                    break
        
        return unique_suggestions
    
    def get_search_analytics(self, user_id: int = None) -> Dict[str, Any]:
        """
        获取搜索分析数据
        
        Args:
            user_id: 用户ID，None表示全局统计
            
        Returns:
            分析数据字典
        """
        try:
            with db_manager.get_session() as session:
                query = session.query(SearchHistory)
                
                if user_id:
                    query = query.filter(SearchHistory.user_id == user_id)
                
                # 总搜索次数
                total_searches = query.count()
                
                # 平均结果数
                avg_results = session.query(
                    func.avg(SearchHistory.results_count)
                ).filter(
                    SearchHistory.user_id == user_id if user_id else True
                ).scalar() or 0
                
                # 平均执行时间
                avg_time = session.query(
                    func.avg(SearchHistory.execution_time)
                ).filter(
                    SearchHistory.user_id == user_id if user_id else True
                ).scalar() or 0
                
                # 最近7天搜索趋势
                from datetime import timedelta
                seven_days_ago = datetime.now() - timedelta(days=7)
                recent_searches = query.filter(
                    SearchHistory.search_time >= seven_days_ago
                ).count()
                
                return {
                    'total_searches': total_searches,
                    'avg_results': round(avg_results, 2),
                    'avg_execution_time': round(avg_time, 2),
                    'recent_searches': recent_searches
                }
                
        except Exception as e:
            self.log_error(e, f"获取搜索分析失败: {e}")
            return {
                'total_searches': 0,
                'avg_results': 0,
                'avg_execution_time': 0,
                'recent_searches': 0
            }
    
    def get_suggestions(self, query: str, limit: int = 10) -> List[str]:
        """
        获取搜索建议
        
        Args:
            query: 输入的查询
            limit: 返回数量限制
            
        Returns:
            建议列表
        """
        with db_manager.get_session() as session:
            # 从搜索历史中获取建议
            suggestions = session.query(SearchHistory.query_text).filter(
                SearchHistory.query_text.contains(query)
            ).group_by(
                SearchHistory.query_text
            ).order_by(
                func.count(SearchHistory.id).desc()
            ).limit(limit).all()
            
            result = [s[0] for s in suggestions]
            
            # 从文档标题中获取建议
            if len(result) < limit:
                title_suggestions = session.query(Document.title).filter(
                    and_(
                        Document.title.contains(query),
                        Document.is_deleted == False
                    )
                ).limit(limit - len(result)).all()
                
                result.extend([s[0] for s in title_suggestions])
            
            return result