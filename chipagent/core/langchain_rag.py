"""
基于LangChain的RAG系统
使用LangChain的VectorStore和Retriever
"""

from typing import List, Dict, Any, Optional
from pathlib import Path

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever
from langchain.chains import RetrievalQA
from langchain_openai import ChatOpenAI

from chipagent.logging_config import LoggerManager
from chipagent.core.config import Config
from chipagent.core.datasheet_loader import DatasheetLoader

logger = LoggerManager.get_logger("core.langchain_rag")


class ChipAgentRAG:
    """基于LangChain的RAG系统"""
    
    def __init__(self, 
                 embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2",
                 chunk_size: int = 500,
                 chunk_overlap: int = 50):
        """初始化RAG系统
        
        Args:
            embedding_model: 嵌入模型名称
            chunk_size: 文本块大小
            chunk_overlap: 文本块重叠大小
        """
        logger.info(f"初始化LangChain RAG系统 (embedding={embedding_model})")
        
        # 初始化嵌入模型
        try:
            self.embeddings = HuggingFaceEmbeddings(
                model_name=embedding_model,
                model_kwargs={'device': 'cpu'},
                encode_kwargs={'normalize_embeddings': True}
            )
            logger.info("嵌入模型初始化成功")
        except Exception as e:
            logger.error(f"嵌入模型初始化失败: {e}")
            raise
        
        # 初始化文本分割器
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", "。", ".", " ", ""]
        )
        
        # 向量存储
        self.vector_store: Optional[FAISS] = None
        self.retriever: Optional[BaseRetriever] = None
        
        # 文档存储
        self.documents: List[Document] = []
        
        logger.info("RAG系统初始化完成")
    
    def add_documents(self, texts: List[str], metadatas: Optional[List[Dict[str, Any]]] = None) -> None:
        """添加文档到知识库
        
        Args:
            texts: 文本列表
            metadatas: 元数据列表（可选）
        """
        if not texts:
            logger.warning("没有文档可添加")
            return
        
        logger.info(f"添加 {len(texts)} 个文档到知识库")
        
        # 创建Document对象
        documents = []
        for i, text in enumerate(texts):
            metadata = metadatas[i] if metadatas and i < len(metadatas) else {}
            documents.append(Document(page_content=text, metadata=metadata))
        
        # 分割文本
        split_docs = self.text_splitter.split_documents(documents)
        logger.info(f"文档分割为 {len(split_docs)} 个块")
        
        # 添加到文档存储
        self.documents.extend(split_docs)
        
        # 创建或更新向量存储
        if self.vector_store is None:
            self.vector_store = FAISS.from_documents(split_docs, self.embeddings)
            logger.info("创建新的FAISS向量存储")
        else:
            self.vector_store.add_documents(split_docs)
            logger.info("更新FAISS向量存储")
        
        # 更新检索器
        self.retriever = self.vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 4}
        )
    
    def add_chip_knowledge(self) -> None:
        """添加芯片设计相关的知识"""
        logger.info("添加芯片设计知识库")
        
        chip_knowledge = [
            "Apple M1是采用5nm工艺的高性能处理器，具有8个CPU核心（4个性能核心和4个能效核心）和8个GPU核心。它的单核性能达到1730分，多核性能达到7700分（Geekbench测试）。功耗范围在3.5W到15W之间，最大TDP不超过25W。",
            
            "NVIDIA H100是用于AI训练的高端GPU，采用5nm工艺制造，配备80GB HBM3显存和12800个CUDA核心。最大功耗为700W，工作温度范围在0-85°C。FP32性能达到66.9 TFLOPS，张量性能高达1985 TFLOPS。",
            
            "芯片功耗管理是现代处理器设计的关键环节，主要技术包括：动态电压频率调节(DVFS)可以根据负载动态调整电压和频率；功率上限设置限制最大功耗；多电压域设计允许不同模块使用不同电压；时钟门控(Clock Gating)在空闲时关闭时钟信号；功率门控(Power Gating)在不使用时完全切断电源。",
            
            "现代处理器通常采用三级缓存层级设计：L1缓存最接近CPU核心，大小通常为32-64KB，访问延迟仅3-4个时钟周期；L2缓存大小为256KB-1MB，延迟10-20个周期；L3缓存是多核心共享的，大小在2-32MB之间，延迟40-75个周期；主内存延迟超过100个周期但容量可扩展。",
            
            "制造工艺节点的演进：28nm工艺成熟稳定，成本较低；14nm/16nm工艺性能和功耗平衡良好；7nm工艺相比10nm性能提升约20%，功耗降低约30%；5nm工艺适合高性能低功耗应用；3nm是目前最先进的工艺，但成本较高。工艺越先进，晶体管密度越高，但良率可能降低，成本也会增加。",
            
            "芯片设计验证方法包括多个层面：仿真(Simulation)通过软件模拟设计行为，适合早期验证；形式化验证(Formal Verification)使用数学方法证明设计正确性，可以发现仿真难以覆盖的问题；硬件仿真(Emulation)使用专用硬件加速仿真，可以运行实际软件；原型验证使用FPGA实现设计，进行真实环境测试。",
            
            "内存带宽是芯片性能的关键瓶颈。优化策略包括：使用更宽的数据总线增加带宽；提高内存频率；实现智能预取机制，提前加载数据；优化缓存策略，提高命中率；使用内存压缩技术减少数据传输量；采用多通道内存架构并行访问。",
            
            "功耗优化技术：时钟门控在模块空闲时关闭时钟，减少动态功耗；体偏压(Body Biasing)调整晶体管阈值电压，平衡性能和漏电流；多电压域技术让不同模块使用最合适的电压；多阈值工艺库(MTCMOS)混合使用高性能和低漏电晶体管；动态功耗管理根据负载实时调整工作状态。",
            
            "芯片成本构成：晶圆成本随工艺节点推进而上升，3nm晶圆可达2万美元；芯片面积直接影响每片晶圆能切割的芯片数量，面积越大成本越高；良率是成功制造的芯片占总数的比例，先进工艺良率通常较低；测试和封装成本也不可忽视；设计和验证的NRE（非经常性工程）成本在先进工艺下可达数千万美元。",
            
            "芯片设计流程：需求分析确定设计目标；架构设计规划整体结构；RTL设计用HDL描述逻辑；功能验证确保逻辑正确；逻辑综合将RTL转换为门级网表；物理设计包括布局布线；时序分析验证时序约束；DFT设计加入可测试性；流片制造；测试封装。整个流程可能需要数年时间。"
        ]
        
        self.add_documents(chip_knowledge)
        logger.info(f"已添加 {len(chip_knowledge)} 条芯片知识")
    
    def add_datasheet_knowledge(self, datasheet_dir: str) -> Dict[str, Any]:
        """从PDF提取的数据表加载知识
        
        Args:
            datasheet_dir: 数据表提取结果目录（包含summary.json的目录）
            
        Returns:
            导入统计信息
        """
        datasheet_path = Path(datasheet_dir)
        
        if not datasheet_path.exists():
            logger.error(f"数据表目录不存在: {datasheet_dir}")
            return {"status": "failed", "error": "目录不存在"}
        
        try:
            # 加载数据表
            loader = DatasheetLoader(str(datasheet_path))
            logger.info(f"加载数据表: {loader.get_product_name()}")
            
            # 加载所有页面
            loader.load_all_pages()
            
            # 获取文档
            documents = loader.get_all_documents()
            
            if not documents:
                logger.warning("数据表无有效文档")
                return {"status": "empty", "product": loader.get_product_name()}
            
            # 添加到知识库
            metadatas = [{"source": f"datasheet_{loader.get_product_name()}"} for _ in documents]
            self.add_documents(documents, metadatas)
            
            # 返回统计信息
            stats = loader.get_metadata_dict()
            stats["status"] = "success"
            stats["documents_added"] = len(documents)
            
            logger.info(f"成功导入数据表: {loader.get_product_name()} ({len(documents)}个文档)")
            
            return stats
            
        except Exception as e:
            logger.error(f"导入数据表失败: {e}")
            return {"status": "failed", "error": str(e)}
    
    def search(self, query: str, k: int = 4) -> List[Document]:
        """搜索相关文档
        
        Args:
            query: 查询文本
            k: 返回的文档数量
            
        Returns:
            相关文档列表
        """
        if not self.vector_store:
            logger.warning("向量存储未初始化")
            return []
        
        logger.debug(f"搜索: {query[:50]}...")
        results = self.vector_store.similarity_search(query, k=k)
        logger.debug(f"找到 {len(results)} 个相关文档")
        
        return results
    
    def search_with_score(self, query: str, k: int = 4) -> List[tuple[Document, float]]:
        """搜索相关文档并返回相似度分数
        
        Args:
            query: 查询文本
            k: 返回的文档数量
            
        Returns:
            (文档, 分数) 元组列表
        """
        if not self.vector_store:
            logger.warning("向量存储未初始化")
            return []
        
        logger.debug(f"搜索(带分数): {query[:50]}...")
        results = self.vector_store.similarity_search_with_score(query, k=k)
        logger.debug(f"找到 {len(results)} 个相关文档")
        
        return results
    
    def get_retriever(self, search_type: str = "similarity", k: int = 4) -> BaseRetriever:
        """获取检索器
        
        Args:
            search_type: 搜索类型 ('similarity' 或 'mmr')
            k: 返回的文档数量
            
        Returns:
            检索器对象
        """
        if not self.vector_store:
            raise ValueError("向量存储未初始化，请先添加文档")
        
        return self.vector_store.as_retriever(
            search_type=search_type,
            search_kwargs={"k": k}
        )
    
    def create_qa_chain(self, llm: Optional[ChatOpenAI] = None) -> RetrievalQA:
        """创建问答链
        
        Args:
            llm: 语言模型（可选，默认使用配置中的模型）
            
        Returns:
            问答链对象
        """
        if not self.retriever:
            raise ValueError("检索器未初始化，请先添加文档")
        
        if llm is None:
            llm = ChatOpenAI(
                model=Config.MODEL,
                api_key=Config.API_KEY,
                base_url=Config.API_BASE,
                temperature=0.3
            )
        
        qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=self.retriever,
            return_source_documents=True,
            verbose=False
        )
        
        logger.info("创建问答链成功")
        return qa_chain
    
    def query(self, question: str, llm: Optional[ChatOpenAI] = None) -> Dict[str, Any]:
        """查询RAG系统
        
        Args:
            question: 问题
            llm: 语言模型（可选）
            
        Returns:
            包含答案和源文档的字典
        """
        if not self.vector_store:
            logger.warning("向量存储未初始化，无法查询")
            return {"answer": "知识库未初始化", "source_documents": []}
        
        logger.info(f"RAG查询: {question[:50]}...")
        
        try:
            qa_chain = self.create_qa_chain(llm)
            result = qa_chain.invoke({"query": question})
            
            logger.info("RAG查询成功")
            return {
                "answer": result.get("result", ""),
                "source_documents": result.get("source_documents", [])
            }
        except Exception as e:
            logger.error(f"RAG查询失败: {e}")
            return {"answer": f"查询失败: {str(e)}", "source_documents": []}
    
    def save_local(self, path: str) -> None:
        """保存向量存储到本地
        
        Args:
            path: 保存路径
        """
        if not self.vector_store:
            logger.warning("向量存储未初始化，无法保存")
            return
        
        try:
            self.vector_store.save_local(path)
            logger.info(f"向量存储已保存到: {path}")
        except Exception as e:
            logger.error(f"保存向量存储失败: {e}")
    
    def load_local(self, path: str) -> None:
        """从本地加载向量存储
        
        Args:
            path: 加载路径
        """
        try:
            self.vector_store = FAISS.load_local(
                path, 
                self.embeddings,
                allow_dangerous_deserialization=True
            )
            self.retriever = self.vector_store.as_retriever(
                search_type="similarity",
                search_kwargs={"k": 4}
            )
            logger.info(f"从 {path} 加载向量存储成功")
        except Exception as e:
            logger.error(f"加载向量存储失败: {e}")
            raise
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息
        
        Returns:
            统计信息字典
        """
        stats = {
            "documents_count": len(self.documents),
            "has_vector_store": self.vector_store is not None,
            "has_retriever": self.retriever is not None
        }
        
        if self.vector_store:
            try:
                stats["vector_count"] = self.vector_store.index.ntotal
            except:
                stats["vector_count"] = "unknown"
        
        return stats
