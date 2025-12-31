"""
XLSX文档解析器
使用openpyxl库解析Excel文件
"""

import logging
from typing import Dict, Any
from .base_parser import BaseParser


class XlsxParser(BaseParser):
    """XLSX文档解析器"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['xlsx', 'xls']
        self.logger = logging.getLogger(__name__)
    
    def is_supported(self, file_path: str) -> bool:
        """检查文件是否支持"""
        return self.get_file_extension(file_path) in self.supported_extensions
    
    def parse(self, file_path: str) -> Dict[str, Any]:
        """
        解析XLSX文件
        
        Args:
            file_path: XLSX文件路径
            
        Returns:
            解析结果字典
        """
        if not self.validate_file(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        try:
            import openpyxl
            
            # 检查是否是旧版xls格式
            if file_path.lower().endswith('.xls'):
                self.logger.warning("旧版.xls格式需要转换为.xlsx")
                # 尝试使用xlrd（如果需要支持旧版格式，需要安装xlrd<2.0.0）
                try:
                    import xlrd
                    workbook = xlrd.open_workbook(file_path, encoding_override='utf-8')
                    
                    content_parts = []
                    
                    for sheet_idx in range(workbook.nsheets):
                        sheet = workbook.sheet_by_index(sheet_idx)
                        sheet_content = []
                        
                        for row_idx in range(sheet.nrows):
                            row_values = []
                            for col_idx in range(sheet.ncols):
                                cell = sheet.cell(row_idx, col_idx)
                                value = str(cell.value) if cell.value else ''
                                row_values.append(value)
                            sheet_content.append(' | '.join(row_values))
                        
                        if sheet_content:
                            content_parts.append(f"--- 工作表: {sheet.name} ---\n" + '\n'.join(sheet_content))
                    
                    content = '\n\n'.join(content_parts)
                    
                    metadata = {
                        'sheet_count': workbook.nsheets,
                        'format': 'xls'
                    }
                    
                    return {
                        'content': content,
                        'text': content,
                        'metadata': metadata
                    }
                except ImportError:
                    self.logger.error("xlrd库未安装，无法解析旧版.xls格式")
                    return {
                        'content': '',
                        'text': '',
                        'metadata': {'error': '不支持旧版.xls格式，请转换为.xlsx'}
                    }
            
            # 解析xlsx格式
            workbook = openpyxl.load_workbook(file_path, read_only=True, data_only=True)
            
            content_parts = []
            
            for sheet_name in workbook.sheetnames:
                sheet = workbook[sheet_name]
                sheet_content = []
                
                for row in sheet.iter_rows(values_only=True):
                    row_values = [str(cell) if cell is not None else '' for cell in row]
                    sheet_content.append(' | '.join(row_values))
                
                if sheet_content:
                    content_parts.append(f"--- 工作表: {sheet_name} ---\n" + '\n'.join(sheet_content))
            
            content = '\n\n'.join(content_parts)
            
            metadata = {
                'sheet_count': len(workbook.sheetnames),
                'format': 'xlsx'
            }
            
            return {
                'content': content,
                'text': content,
                'metadata': metadata
            }
            
        except ImportError:
            self.logger.error("openpyxl库未安装，请运行: pip install openpyxl")
            raise ImportError("需要安装openpyxl库")
        except Exception as e:
            self.logger.error(f"解析XLSX文件失败: {e}")
            raise