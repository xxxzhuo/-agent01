"""
数据表加载器模块
支持从PDF提取的结构化数据加载和处理
"""

import json
import csv
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from chipagent.logging_config import LoggerManager

logger = LoggerManager.get_logger("core.datasheet_loader")


@dataclass
class DatasheetMetadata:
    """数据表元数据"""
    product_name: str
    source_pdf: str
    page_count: int
    output_dir: Path
    image_count: int = 0
    table_count: int = 0
    text_page_count: int = 0


@dataclass
class DatasheetPage:
    """数据表页面"""
    page_num: int
    text: str
    tables: List[Dict[str, Any]] = None
    images: List[str] = None
    
    def __post_init__(self):
        if self.tables is None:
            self.tables = []
        if self.images is None:
            self.images = []


class DatasheetLoader:
    """数据表加载器 - 加载PDF提取的数据"""
    
    def __init__(self, datasheet_dir: str):
        """初始化加载器
        
        Args:
            datasheet_dir: 数据表提取结果目录路径
        """
        self.datasheet_dir = Path(datasheet_dir)
        if not self.datasheet_dir.exists():
            raise FileNotFoundError(f"数据表目录不存在: {datasheet_dir}")
        
        logger.info(f"初始化数据表加载器: {datasheet_dir}")
        self.metadata = self._load_metadata()
        self.pages: Dict[int, DatasheetPage] = {}
    
    def _load_metadata(self) -> DatasheetMetadata:
        """加载元数据"""
        summary_file = self.datasheet_dir / "summary.json"
        
        if not summary_file.exists():
            logger.warning("summary.json不存在，使用默认元数据")
            return DatasheetMetadata(
                product_name="Unknown",
                source_pdf="unknown.pdf",
                page_count=0,
                output_dir=self.datasheet_dir
            )
        
        with open(summary_file, 'r', encoding='utf-8') as f:
            summary = json.load(f)
        
        metadata = DatasheetMetadata(
            product_name=self._extract_product_name(summary.get('input_pdf', '')),
            source_pdf=summary.get('input_pdf', 'unknown.pdf'),
            page_count=summary.get('page_count', 0),
            output_dir=self.datasheet_dir,
            image_count=summary.get('images', {}).get('count', 0),
            table_count=summary.get('datasheet', {}).get('count', 0),
            text_page_count=summary.get('text', {}).get('count', 0)
        )
        
        logger.info(f"加载数据表: {metadata.product_name} ({metadata.page_count}页, "
                   f"表格数: {metadata.table_count}, 图像数: {metadata.image_count})")
        return metadata
    
    def _extract_product_name(self, pdf_name: str) -> str:
        """从PDF名称提取产品名称"""
        if pdf_name:
            return pdf_name.replace('.pdf', '').replace('.PDF', '')
        return "Unknown"
    
    def load_all_pages(self) -> Dict[int, DatasheetPage]:
        """加载所有页面数据"""
        logger.info("加载所有页面数据...")
        
        text_dir = self.datasheet_dir / "text"
        if not text_dir.exists():
            logger.warning("文本目录不存在")
            return {}
        
        for text_file in sorted(text_dir.glob("*.txt")):
            page_num = self._extract_page_num(text_file.name)
            if page_num is not None:
                self._load_page(page_num)
        
        logger.info(f"已加载{len(self.pages)}个页面")
        return self.pages
    
    def _load_page(self, page_num: int) -> DatasheetPage:
        """加载单个页面的数据"""
        # 加载文本
        text = self._load_page_text(page_num)
        
        # 加载表格
        tables = self._load_page_tables(page_num)
        
        # 加载图像
        images = self._load_page_images(page_num)
        
        page = DatasheetPage(
            page_num=page_num,
            text=text,
            tables=tables,
            images=images
        )
        
        self.pages[page_num] = page
        logger.debug(f"已加载第{page_num}页 (文本: {len(text)}字, "
                    f"表格: {len(tables)}个, 图像: {len(images)}个)")
        
        return page
    
    def _load_page_text(self, page_num: int) -> str:
        """加载页面文本"""
        text_file = self.datasheet_dir / "text" / f"page-{page_num}.txt"
        
        if text_file.exists():
            with open(text_file, 'r', encoding='utf-8') as f:
                return f.read().strip()
        
        return ""
    
    def _load_page_tables(self, page_num: int) -> List[Dict[str, Any]]:
        """加载页面表格"""
        tables = []
        
        # 从JSONL文件加载表格元数据
        tables_jsonl = self.datasheet_dir / "datasheet" / "tables.jsonl"
        if tables_jsonl.exists():
            with open(tables_jsonl, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        table_data = json.loads(line)
                        if table_data.get('page') == page_num:
                            tables.append(table_data)
                    except json.JSONDecodeError:
                        logger.warning(f"无法解析表格JSON: {line[:50]}")
        
        return tables
    
    def _load_page_images(self, page_num: int) -> List[str]:
        """加载页面图像"""
        images = []
        
        images_dir = self.datasheet_dir / "images"
        if images_dir.exists():
            image_pattern = f"page-{page_num}-image-*.png"
            for img_file in sorted(images_dir.glob(image_pattern)):
                images.append(str(img_file))
        
        return images
    
    def _extract_page_num(self, filename: str) -> Optional[int]:
        """从文件名提取页码"""
        try:
            parts = filename.replace('.txt', '').split('-')
            if len(parts) >= 2 and parts[0] == 'page':
                return int(parts[1])
        except (ValueError, IndexError):
            pass
        return None
    
    def get_page(self, page_num: int) -> Optional[DatasheetPage]:
        """获取单个页面"""
        if page_num not in self.pages:
            self._load_page(page_num)
        return self.pages.get(page_num)
    
    def get_product_name(self) -> str:
        """获取产品名称"""
        return self.metadata.product_name
    
    def get_all_text(self) -> str:
        """获取所有页面的文本（连接）"""
        all_text = []
        
        for page_num in sorted(self.pages.keys()):
            page = self.pages[page_num]
            if page.text:
                all_text.append(f"=== 第{page_num}页 ===\n{page.text}")
        
        return "\n\n".join(all_text)
    
    def get_all_documents(self) -> List[str]:
        """生成用于RAG的文档列表
        
        Returns:
            文档文本列表，每个文档是一页的内容
        """
        documents = []
        
        # 确保已加载所有页面
        if not self.pages:
            self.load_all_pages()
        
        for page_num in sorted(self.pages.keys()):
            page = self.pages[page_num]
            
            # 构建页面文档
            doc_parts = []
            
            # 产品信息
            doc_parts.append(f"产品: {self.metadata.product_name}")
            doc_parts.append(f"页码: {page_num}/{self.metadata.page_count}")
            
            # 文本内容
            if page.text:
                doc_parts.append("内容:")
                doc_parts.append(page.text)
            
            # 表格信息
            if page.tables:
                doc_parts.append(f"包含 {len(page.tables)} 个表格")
                for table in page.tables:
                    table_desc = self._format_table_for_document(table)
                    if table_desc:
                        doc_parts.append(table_desc)
            
            # 图像信息
            if page.images:
                doc_parts.append(f"包含 {len(page.images)} 个图像")
            
            # 组合文档
            doc = "\n".join(doc_parts)
            documents.append(doc)
        
        logger.info(f"生成{len(documents)}个文档用于RAG")
        return documents
    
    def _format_table_for_document(self, table: Dict[str, Any]) -> str:
        """格式化表格用于文档"""
        if 'data' not in table:
            return ""
        
        data = table['data']
        if not data:
            return ""
        
        # 简单的表格格式化
        lines = []
        lines.append(f"表格 (第{table.get('page')}页, 索引{table.get('table_index')}):")
        
        for row in data:
            if row:
                # 清理行数据
                clean_row = [str(cell).replace('\n', ' ').strip() if cell else "" for cell in row]
                lines.append(" | ".join(clean_row))
        
        return "\n".join(lines)
    
    def get_metadata_dict(self) -> Dict[str, Any]:
        """获取元数据字典"""
        return {
            "product_name": self.metadata.product_name,
            "source_pdf": self.metadata.source_pdf,
            "page_count": self.metadata.page_count,
            "image_count": self.metadata.image_count,
            "table_count": self.metadata.table_count,
            "text_page_count": self.metadata.text_page_count,
            "loaded_pages": len(self.pages)
        }
