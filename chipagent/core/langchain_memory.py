"""
基于LangChain的Memory管理模块
使用LangChain的Memory系统
"""

from typing import Dict, Any, List, Optional
from langchain.memory import ConversationBufferMemory, ConversationSummaryMemory
from langchain_core.chat_history import BaseChatMessageHistory, InMemoryChatMessageHistory
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_openai import ChatOpenAI
from chipagent.logging_config import LoggerManager
from chipagent.core.config import Config

logger = LoggerManager.get_logger("core.langchain_memory")


class ChipAgentMemory:
    """基于LangChain的芯片助手Memory管理器"""
    
    def __init__(self, 
                 memory_type: str = "buffer",
                 max_token_limit: int = 2000,
                 return_messages: bool = True):
        """初始化Memory管理器
        
        Args:
            memory_type: Memory类型 ('buffer' 或 'summary')
            max_token_limit: 最大token限制
            return_messages: 是否返回消息对象（True）或字符串（False）
        """
        logger.info(f"初始化LangChain Memory (type={memory_type})")
        
        self.memory_type = memory_type
        self.return_messages = return_messages
        
        # 初始化聊天历史存储
        self.chat_history = InMemoryChatMessageHistory()
        
        # 根据类型创建Memory
        if memory_type == "summary":
            llm = ChatOpenAI(
                model=Config.MODEL,
                api_key=Config.API_KEY,
                base_url=Config.API_BASE,
                temperature=0.3
            )
            self.memory = ConversationSummaryMemory(
                llm=llm,
                chat_memory=self.chat_history,
                return_messages=return_messages,
                max_token_limit=max_token_limit
            )
            logger.info("使用ConversationSummaryMemory")
        else:
            self.memory = ConversationBufferMemory(
                chat_memory=self.chat_history,
                return_messages=return_messages,
                max_token_limit=max_token_limit
            )
            logger.info("使用ConversationBufferMemory")
        
        # 存储长期记忆（关键事实）
        self.long_term_facts: Dict[str, Any] = {}
    
    def add_user_message(self, content: str, metadata: Optional[Dict[str, Any]] = None) -> None:
        """添加用户消息
        
        Args:
            content: 消息内容
            metadata: 元数据（可选）
        """
        logger.debug(f"添加用户消息: {content[:50]}...")
        message = HumanMessage(content=content)
        if metadata:
            message.additional_kwargs = metadata
        self.chat_history.add_message(message)
    
    def add_ai_message(self, content: str, metadata: Optional[Dict[str, Any]] = None) -> None:
        """添加AI消息
        
        Args:
            content: 消息内容
            metadata: 元数据（可选）
        """
        logger.debug(f"添加AI消息: {content[:50]}...")
        message = AIMessage(content=content)
        if metadata:
            message.additional_kwargs = metadata
        self.chat_history.add_message(message)
    
    def add_system_message(self, content: str) -> None:
        """添加系统消息
        
        Args:
            content: 消息内容
        """
        logger.debug(f"添加系统消息: {content[:50]}...")
        self.chat_history.add_message(SystemMessage(content=content))
    
    def get_messages(self) -> List[BaseMessage]:
        """获取所有消息
        
        Returns:
            消息列表
        """
        return self.chat_history.messages
    
    def get_message_dicts(self) -> List[Dict[str, str]]:
        """获取消息字典列表（用于API调用）
        
        Returns:
            消息字典列表
        """
        messages = []
        for msg in self.chat_history.messages:
            if isinstance(msg, HumanMessage):
                messages.append({"role": "user", "content": msg.content})
            elif isinstance(msg, AIMessage):
                messages.append({"role": "assistant", "content": msg.content})
            elif isinstance(msg, SystemMessage):
                messages.append({"role": "system", "content": msg.content})
        return messages
    
    def get_context(self, k: int = 5) -> str:
        """获取最近k轮对话的上下文
        
        Args:
            k: 最近k条消息
            
        Returns:
            上下文字符串
        """
        messages = self.chat_history.messages[-k:] if len(self.chat_history.messages) > k else self.chat_history.messages
        context_parts = []
        for msg in messages:
            role = "用户" if isinstance(msg, HumanMessage) else "助手" if isinstance(msg, AIMessage) else "系统"
            context_parts.append(f"{role}: {msg.content}")
        return "\n".join(context_parts)
    
    def clear(self) -> None:
        """清空对话历史"""
        logger.info("清空对话历史")
        self.chat_history.clear()
        self.long_term_facts.clear()
    
    def save_context(self, inputs: Dict[str, Any], outputs: Dict[str, str]) -> None:
        """保存对话上下文到Memory
        
        Args:
            inputs: 输入字典
            outputs: 输出字典
        """
        self.memory.save_context(inputs, outputs)
    
    def load_memory_variables(self, inputs: Dict[str, Any] = None) -> Dict[str, Any]:
        """加载Memory变量
        
        Args:
            inputs: 输入字典（可选）
            
        Returns:
            Memory变量字典
        """
        return self.memory.load_memory_variables(inputs or {})
    
    # ============= 长期记忆管理 =============
    
    def add_fact(self, key: str, value: Any) -> None:
        """添加长期事实
        
        Args:
            key: 键
            value: 值
        """
        logger.debug(f"添加长期事实: {key} = {value}")
        self.long_term_facts[key] = value
    
    def get_fact(self, key: str) -> Optional[Any]:
        """获取长期事实
        
        Args:
            key: 键
            
        Returns:
            值或None
        """
        return self.long_term_facts.get(key)
    
    def get_all_facts(self) -> Dict[str, Any]:
        """获取所有长期事实
        
        Returns:
            所有事实的字典
        """
        return self.long_term_facts.copy()
    
    def remove_fact(self, key: str) -> None:
        """移除长期事实
        
        Args:
            key: 键
        """
        if key in self.long_term_facts:
            logger.debug(f"移除长期事实: {key}")
            del self.long_term_facts[key]
    
    # ============= 统计信息 =============
    
    def get_message_count(self) -> int:
        """获取消息数量
        
        Returns:
            消息总数
        """
        return len(self.chat_history.messages)
    
    def get_summary(self) -> str:
        """获取Memory摘要
        
        Returns:
            摘要字符串
        """
        summary = f"Memory类型: {self.memory_type}\n"
        summary += f"消息总数: {self.get_message_count()}\n"
        summary += f"长期事实数: {len(self.long_term_facts)}\n"
        
        if self.memory_type == "summary":
            # 如果是Summary Memory，获取摘要
            try:
                memory_vars = self.load_memory_variables()
                if "history" in memory_vars:
                    summary += f"对话摘要: {memory_vars['history']}\n"
            except Exception as e:
                logger.warning(f"无法获取Memory摘要: {e}")
        
        return summary


class ConversationMemoryWithWindow(ChipAgentMemory):
    """带窗口的对话Memory（只保留最近N轮对话）"""
    
    def __init__(self, window_size: int = 10, **kwargs):
        """初始化带窗口的Memory
        
        Args:
            window_size: 窗口大小（保留的对话轮数）
            **kwargs: 其他参数
        """
        super().__init__(**kwargs)
        self.window_size = window_size
        logger.info(f"使用窗口Memory (window_size={window_size})")
    
    def add_user_message(self, content: str, metadata: Optional[Dict[str, Any]] = None) -> None:
        """添加用户消息并维护窗口大小"""
        super().add_user_message(content, metadata)
        self._maintain_window()
    
    def add_ai_message(self, content: str, metadata: Optional[Dict[str, Any]] = None) -> None:
        """添加AI消息并维护窗口大小"""
        super().add_ai_message(content, metadata)
        self._maintain_window()
    
    def _maintain_window(self) -> None:
        """维护窗口大小"""
        messages = self.chat_history.messages
        if len(messages) > self.window_size * 2:  # 每轮包括用户和AI两条消息
            # 移除最早的消息
            excess = len(messages) - self.window_size * 2
            for _ in range(excess):
                messages.pop(0)
            logger.debug(f"维护窗口大小，移除了 {excess} 条早期消息")
