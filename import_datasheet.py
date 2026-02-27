#!/usr/bin/env python3
"""
数据表知识库导入脚本
将PDF提取的结构化数据导入到向量数据库中
"""

import sys
import json
from pathlib import Path
from typing import List, Optional

from chipagent.logging_config import LoggerManager
from chipagent.core.vector_db import VectorDatabase
from chipagent.core.datasheet_loader import DatasheetLoader

logger = LoggerManager.get_logger("datasheet_importer")


def load_datasheets_from_directory(datasheet_base_dir: str) -> List[DatasheetLoader]:
    """从目录加载多个数据表
    
    Args:
        datasheet_base_dir: 包含多个数据表提取结果的基目录
        
    Returns:
        DatasheetLoader列表
    """
    base_path = Path(datasheet_base_dir)
    loaders = []
    
    logger.info(f"扫描数据表目录: {datasheet_base_dir}")
    
    # 查找所有包含summary.json的目录
    for summary_file in base_path.glob('*/summary.json'):
        datasheet_dir = summary_file.parent
        try:
            loader = DatasheetLoader(str(datasheet_dir))
            loaders.append(loader)
            logger.info(f"加载数据表: {loader.get_product_name()}")
        except Exception as e:
            logger.error(f"加载数据表失败 {datasheet_dir}: {e}")
    
    if not loaders:
        logger.warning(f"未找到数据表，目录: {datasheet_base_dir}")
    else:
        logger.info(f"成功加载{len(loaders)}个数据表")
    
    return loaders


def import_datasheet_to_vector_db(
    vector_db: VectorDatabase,
    datasheet_loader: DatasheetLoader,
    batch_size: int = 50
) -> int:
    """将单个数据表导入到向量数据库
    
    Args:
        vector_db: 向量数据库实例
        datasheet_loader: 数据表加载器
        batch_size: 批处理大小
        
    Returns:
        导入的文档数量
    """
    logger.info(f"开始导入数据表: {datasheet_loader.get_product_name()}")
    
    # 加载所有页面
    datasheet_loader.load_all_pages()
    
    # 获取文档
    documents = datasheet_loader.get_all_documents()
    
    if not documents:
        logger.warning(f"数据表无文档: {datasheet_loader.get_product_name()}")
        return 0
    
    # 添加元数据到文档
    metadata = datasheet_loader.get_metadata_dict()
    
    # 批量添加文档
    for i in range(0, len(documents), batch_size):
        batch = documents[i:i+batch_size]
        try:
            vector_db.add_documents(batch)
            logger.info(f"已导入 {min(i+batch_size, len(documents))}/{len(documents)} 个文档")
        except Exception as e:
            logger.error(f"导入批次失败: {e}")
    
    logger.info(f"成功导入数据表: {datasheet_loader.get_product_name()} "
               f"({len(documents)}个文档)")
    
    return len(documents)


def import_datasheets_to_vector_db(
    vector_db: VectorDatabase,
    datasheet_dir: str,
    batch_size: int = 50
) -> dict:
    """将多个数据表导入到向量数据库
    
    Args:
        vector_db: 向量数据库实例
        datasheet_dir: 数据表基目录
        batch_size: 批处理大小
        
    Returns:
        导入统计信息
    """
    loaders = load_datasheets_from_directory(datasheet_dir)
    
    total_documents = 0
    total_datasheets = len(loaders)
    
    for loader in loaders:
        try:
            count = import_datasheet_to_vector_db(vector_db, loader, batch_size)
            total_documents += count
        except Exception as e:
            logger.error(f"导入失败: {loader.get_product_name()}: {e}")
    
    stats = {
        "total_datasheets": total_datasheets,
        "total_documents": total_documents,
        "vector_db_stats": vector_db.get_stats()
    }
    
    logger.info(f"导入完成: {total_datasheets}个数据表, {total_documents}个文档")
    
    return stats


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="数据表知识库导入工具")
    parser.add_argument(
        "datasheet_dir",
        help="数据表提取结果目录（包含summary.json的目录或其父级目录）"
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=50,
        help="批处理大小 (默认: 50)"
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        help="仅显示导入统计信息"
    )
    
    args = parser.parse_args()
    
    datasheet_path = Path(args.datasheet_dir)
    
    if not datasheet_path.exists():
        logger.error(f"路径不存在: {args.datasheet_dir}")
        sys.exit(1)
    
    # 初始化向量数据库
    logger.info("初始化向量数据库...")
    try:
        vector_db = VectorDatabase()
    except Exception as e:
        logger.error(f"初始化向量数据库失败: {e}")
        sys.exit(1)
    
    # 导入数据表
    try:
        if args.stats:
            # 仅显示统计信息
            if (datasheet_path / "summary.json").exists():
                loader = DatasheetLoader(str(datasheet_path))
                stats = loader.get_metadata_dict()
                print(json.dumps(stats, indent=2, ensure_ascii=False))
            else:
                logger.info("扫描多个数据表...")
                loaders = load_datasheets_from_directory(str(datasheet_path))
                for loader in loaders:
                    stats = loader.get_metadata_dict()
                    print(f"\n{loader.get_product_name()}:")
                    print(json.dumps(stats, indent=2, ensure_ascii=False))
        else:
            # 执行导入
            stats = import_datasheets_to_vector_db(
                vector_db,
                str(datasheet_path),
                args.batch_size
            )
            
            print("\n=== 导入统计 ===")
            print(json.dumps(stats, indent=2, ensure_ascii=False))
            
    except Exception as e:
        logger.error(f"导入过程出错: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
