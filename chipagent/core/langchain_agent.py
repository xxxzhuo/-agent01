"""
基于LangChain的芯片研发助手Agent
使用LangChain Agent框架和LCEL
"""

from typing import List, Dict, Any, Optional, Sequence
from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.tools import BaseTool
from langchain_core.runnables import RunnablePassthrough

from chipagent.logging_config import LoggerManager
from chipagent.core.config import Config
from chipagent.core.langchain_memory import ChipAgentMemory
from chipagent.core.langchain_rag import ChipAgentRAG
from chipagent.tools.langchain_tools import get_all_tools

logger = LoggerManager.get_logger("core.langchain_agent")


class ChipAgent:
    """基于LangChain的芯片研发助手Agent"""
    
    def __init__(self, 
                 use_rag: bool = True,
                 memory_type: str = "buffer",
                 verbose: bool = False):
        """初始化Agent
        
        Args:
            use_rag: 是否使用RAG系统
            memory_type: Memory类型 ('buffer' 或 'summary')
            verbose: 是否输出详细日志
        """
        logger.info("初始化LangChain ChipAgent...")
        
        self.verbose = verbose
        
        # 初始化配置
        if not Config.validate():
            logger.error("配置验证失败")
            raise ValueError("配置无效，请检查API密钥等设置")
        
        # 初始化LLM
        self.llm = ChatOpenAI(
            model=Config.MODEL,
            api_key=Config.API_KEY,
            base_url=Config.API_BASE,
            temperature=Config.TEMPERATURE,
            max_tokens=Config.MAX_TOKENS
        )
        logger.info(f"LLM初始化完成: {Config.MODEL}")
        
        # 初始化Memory
        self.memory = ChipAgentMemory(
            memory_type=memory_type,
            return_messages=True
        )
        logger.info("Memory初始化完成")
        
        # 初始化工具
        self.tools: List[BaseTool] = get_all_tools()
        logger.info(f"已加载 {len(self.tools)} 个工具")
        
        # 初始化RAG系统
        self.rag: Optional[ChipAgentRAG] = None
        if use_rag:
            try:
                self.rag = ChipAgentRAG()
                self.rag.add_chip_knowledge()
                logger.info("RAG系统初始化完成")
            except Exception as e:
                logger.warning(f"RAG系统初始化失败: {e}")
                self.rag = None
        
        # 创建Agent
        self.agent_executor = self._create_agent()
        logger.info("ChipAgent初始化完成")
    
    def _create_agent(self) -> AgentExecutor:
        """创建Agent执行器
        
        Returns:
            Agent执行器
        """
        logger.info("创建LangChain Agent执行器...")
        
        # 创建系统提示词
        system_message = """你是一个专业的芯片研发助手，精通芯片设计、架构分析、工艺选择、功耗优化等领域。

你的职责：
1. 回答芯片设计和研发相关的问题
2. 提供专业的技术建议和优化方案
3. 帮助用户查询芯片规格、分析架构、选择工艺
4. 生成测试计划、验证设计、估算成本

工作原则：
- 使用提供的工具来获取准确的信息
- 基于事实和数据给出建议
- 解释你的推理过程
- 如果不确定，请明确说明
- 保持专业和友好的态度

可用工具：
{tools}

请根据用户的问题，选择合适的工具来帮助回答。"""
        
        # 创建提示词模板
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_message),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad")
        ])
        
        # 创建Agent
        agent = create_openai_functions_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=prompt
        )
        
        # 创建Agent执行器
        agent_executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=self.verbose,
            max_iterations=15,
            max_execution_time=None,
            early_stopping_method="generate",
            handle_parsing_errors=True,
            return_intermediate_steps=False
        )
        
        logger.info("Agent执行器创建完成")
        return agent_executor
    
    def chat(self, user_input: str, use_rag: bool = True) -> str:
        """与Agent对话
        
        Args:
            user_input: 用户输入
            use_rag: 是否使用RAG增强（如果可用）
            
        Returns:
            Agent响应
        """
        logger.info(f"处理用户输入: {user_input[:50]}...")
        
        # 添加用户消息到Memory
        self.memory.add_user_message(user_input)
        
        # 如果启用RAG，先检索相关知识
        context = ""
        if use_rag and self.rag and self.rag.vector_store:
            try:
                docs = self.rag.search(user_input, k=3)
                if docs:
                    context = "\n相关知识:\n"
                    for i, doc in enumerate(docs, 1):
                        context += f"{i}. {doc.page_content}\n"
                    logger.debug(f"RAG检索到 {len(docs)} 个相关文档")
            except Exception as e:
                logger.warning(f"RAG检索失败: {e}")
        
        # 构建输入
        enhanced_input = user_input
        if context:
            enhanced_input = f"{context}\n\n用户问题: {user_input}"
        
        try:
            # 获取聊天历史
            chat_history = self.memory.get_messages()
            
            # 调用Agent
            response = self.agent_executor.invoke({
                "input": enhanced_input,
                "chat_history": chat_history
            })
            
            # 提取响应文本
            output = response.get("output", "抱歉，我无法生成响应。")
            
            # 添加AI响应到Memory
            self.memory.add_ai_message(output)
            
            logger.info("响应生成成功")
            return output
            
        except Exception as e:
            logger.error(f"处理失败: {e}", exc_info=True)
            error_msg = f"处理您的请求时出错: {str(e)}"
            self.memory.add_ai_message(error_msg)
            return error_msg
    
    def reset_conversation(self) -> None:
        """重置对话历史"""
        logger.info("重置对话历史")
        self.memory.clear()
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        """获取对话历史
        
        Returns:
            消息字典列表
        """
        return self.memory.get_message_dicts()
    
    def add_datasheet(self, datasheet_dir: str) -> Dict[str, Any]:
        """添加数据表到知识库
        
        Args:
            datasheet_dir: 数据表目录
            
        Returns:
            导入结果
        """
        if not self.rag:
            logger.warning("RAG系统未启用")
            return {"status": "failed", "error": "RAG系统未启用"}
        
        return self.rag.add_datasheet_knowledge(datasheet_dir)
    
    def search_knowledge(self, query: str, k: int = 4) -> List[Dict[str, Any]]:
        """搜索知识库
        
        Args:
            query: 查询文本
            k: 返回数量
            
        Returns:
            文档列表
        """
        if not self.rag or not self.rag.vector_store:
            logger.warning("RAG系统未初始化或知识库为空")
            return []
        
        try:
            docs = self.rag.search(query, k=k)
            return [{"content": doc.page_content, "metadata": doc.metadata} for doc in docs]
        except Exception as e:
            logger.error(f"搜索失败: {e}")
            return []
    
    def get_tools_info(self) -> List[Dict[str, Any]]:
        """获取所有工具的信息
        
        Returns:
            工具信息列表
        """
        tools_info = []
        for tool in self.tools:
            tools_info.append({
                "name": tool.name,
                "description": tool.description,
                "args": tool.args
            })
        return tools_info
    
    def get_stats(self) -> Dict[str, Any]:
        """获取统计信息
        
        Returns:
            统计信息字典
        """
        stats = {
            "model": Config.MODEL,
            "tools_count": len(self.tools),
            "memory_messages": self.memory.get_message_count(),
            "memory_type": self.memory.memory_type,
            "rag_enabled": self.rag is not None
        }
        
        if self.rag:
            stats["rag_stats"] = self.rag.get_stats()
        
        return stats
    
    def save_rag_index(self, path: str) -> None:
        """保存RAG索引
        
        Args:
            path: 保存路径
        """
        if self.rag:
            self.rag.save_local(path)
            logger.info(f"RAG索引已保存到: {path}")
        else:
            logger.warning("RAG系统未启用，无法保存")
    
    def load_rag_index(self, path: str) -> None:
        """加载RAG索引
        
        Args:
            path: 加载路径
        """
        if not self.rag:
            # 如果RAG未初始化，先初始化
            self.rag = ChipAgentRAG()
        
        self.rag.load_local(path)
        logger.info(f"RAG索引已从 {path} 加载")


class ChipAgentWithChain(ChipAgent):
    """带有自定义Chain的ChipAgent（使用LCEL）"""
    
    def __init__(self, **kwargs):
        """初始化"""
        super().__init__(**kwargs)
        self._setup_custom_chain()
    
    def _setup_custom_chain(self) -> None:
        """设置自定义Chain"""
        logger.info("设置自定义LCEL Chain...")
        
        from langchain_core.output_parsers import StrOutputParser
        from langchain_core.runnables import RunnableLambda
        
        # 创建一个简单的Chain示例
        def format_docs(docs):
            return "\n\n".join([doc.page_content for doc in docs])
        
        if self.rag and self.rag.retriever:
            # RAG Chain
            self.rag_chain = (
                {"context": self.rag.retriever | RunnableLambda(format_docs), 
                 "question": RunnablePassthrough()}
                | ChatPromptTemplate.from_template(
                    "基于以下上下文回答问题:\n\n{context}\n\n问题: {question}")
                | self.llm
                | StrOutputParser()
            )
            logger.info("RAG Chain创建成功")
    
    def ask_with_rag_chain(self, question: str) -> str:
        """使用RAG Chain回答问题
        
        Args:
            question: 问题
            
        Returns:
            答案
        """
        if not hasattr(self, 'rag_chain'):
            return "RAG Chain未初始化"
        
        try:
            answer = self.rag_chain.invoke(question)
            return answer
        except Exception as e:
            logger.error(f"RAG Chain调用失败: {e}")
            return f"查询失败: {str(e)}"
