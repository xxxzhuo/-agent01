"""
基于LangGraph的多Agent协作系统
使用LangGraph实现复杂的Agent工作流
"""

from typing import TypedDict, Annotated, Sequence, Dict, Any, List
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolExecutor, ToolInvocation

from chipagent.logging_config import LoggerManager
from chipagent.core.config import Config
from chipagent.tools.langchain_tools import get_all_tools

logger = LoggerManager.get_logger("core.multi_agent")


# ============= 状态定义 =============

class AgentState(TypedDict):
    """Agent状态"""
    messages: Annotated[Sequence[BaseMessage], "对话消息"]
    current_task: str
    results: Dict[str, Any]
    next_agent: str


# ============= 专门化的Agent =============

class SpecializedAgent:
    """专门化的Agent基类"""
    
    def __init__(self, name: str, role: str, instructions: str):
        """初始化专门化Agent
        
        Args:
            name: Agent名称
            role: Agent角色
            instructions: 指令说明
        """
        self.name = name
        self.role = role
        self.instructions = instructions
        
        # 初始化LLM
        self.llm = ChatOpenAI(
            model=Config.MODEL,
            api_key=Config.API_KEY,
            base_url=Config.API_BASE,
            temperature=0.3
        )
        
        logger.info(f"初始化专门化Agent: {name} ({role})")
    
    def process(self, state: AgentState) -> AgentState:
        """处理任务
        
        Args:
            state: 当前状态
            
        Returns:
            更新后的状态
        """
        logger.info(f"{self.name} 开始处理任务")
        
        # 获取最后的用户消息
        last_message = state["messages"][-1] if state["messages"] else None
        
        if not last_message:
            return state
        
        # 构建提示
        prompt = f"""你是{self.role}。
        
{self.instructions}

任务: {state.get('current_task', '未指定')}

用户输入: {last_message.content if hasattr(last_message, 'content') else str(last_message)}

请根据你的专长提供分析和建议。"""
        
        try:
            # 调用LLM
            response = self.llm.invoke([HumanMessage(content=prompt)])
            
            # 更新结果
            if "results" not in state:
                state["results"] = {}
            state["results"][self.name] = response.content
            
            # 添加消息
            state["messages"].append(AIMessage(
                content=f"[{self.name}]: {response.content}",
                name=self.name
            ))
            
            logger.info(f"{self.name} 完成处理")
            
        except Exception as e:
            logger.error(f"{self.name} 处理失败: {e}")
            state["results"][self.name] = f"处理失败: {str(e)}"
        
        return state


class AnalyzerAgent(SpecializedAgent):
    """分析Agent"""
    
    def __init__(self):
        super().__init__(
            name="Analyzer",
            role="芯片架构分析专家",
            instructions="""你的职责是分析芯片架构、性能特性和设计权衡。
重点关注：
- 架构设计优缺点
- 性能瓶颈分析
- 可扩展性评估
- 与其他芯片的对比"""
        )


class OptimizerAgent(SpecializedAgent):
    """优化Agent"""
    
    def __init__(self):
        super().__init__(
            name="Optimizer",
            role="芯片优化专家",
            instructions="""你的职责是提供芯片设计优化建议。
重点关注：
- 功耗优化策略
- 性能提升方案
- 面积优化技术
- 热管理方案"""
        )


class VerifierAgent(SpecializedAgent):
    """验证Agent"""
    
    def __init__(self):
        super().__init__(
            name="Verifier",
            role="芯片验证专家",
            instructions="""你的职责是设计验证方案和测试策略。
重点关注：
- 验证方法选择
- 测试用例设计
- 覆盖率分析
- 验证流程规划"""
        )


class ProcessSelectorAgent(SpecializedAgent):
    """工艺选择Agent"""
    
    def __init__(self):
        super().__init__(
            name="ProcessSelector",
            role="制造工艺选择专家",
            instructions="""你的职责是推荐合适的制造工艺。
重点关注：
- 工艺节点选择
- 成本效益分析
- 良率预估
- 风险评估"""
        )


class EstimatorAgent(SpecializedAgent):
    """成本估算Agent"""
    
    def __init__(self):
        super().__init__(
            name="Estimator",
            role="成本和良率估算专家",
            instructions="""你的职责是估算芯片的成本和良率。
重点关注：
- 制造成本分析
- 良率预测
- NRE成本评估
- ROI分析"""
        )


# ============= 协调器Agent =============

class CoordinatorAgent:
    """协调器Agent - 负责任务分配和结果汇总"""
    
    def __init__(self):
        """初始化协调器"""
        self.llm = ChatOpenAI(
            model=Config.MODEL,
            api_key=Config.API_KEY,
            base_url=Config.API_BASE,
            temperature=0.5
        )
        logger.info("初始化协调器Agent")
    
    def analyze_query(self, query: str) -> Dict[str, Any]:
        """分析用户查询，确定需要哪些专门化Agent
        
        Args:
            query: 用户查询
            
        Returns:
            分析结果
        """
        prompt = f"""分析以下用户查询，确定需要哪些专门化的Agent来处理。

可用的Agent:
1. Analyzer - 芯片架构分析
2. Optimizer - 设计优化建议
3. Verifier - 验证和测试
4. ProcessSelector - 工艺选择
5. Estimator - 成本估算

用户查询: {query}

请列出需要的Agent（用逗号分隔），并简要说明原因。
格式: Agent1,Agent2,Agent3|原因说明"""
        
        try:
            response = self.llm.invoke([HumanMessage(content=prompt)])
            content = response.content
            
            # 解析响应
            if "|" in content:
                agents_str, reason = content.split("|", 1)
            else:
                agents_str = content
                reason = "基于任务需求"
            
            agents = [a.strip() for a in agents_str.split(",")]
            
            return {
                "agents": agents,
                "reason": reason.strip()
            }
        except Exception as e:
            logger.error(f"查询分析失败: {e}")
            # 默认使用Analyzer
            return {
                "agents": ["Analyzer"],
                "reason": "分析失败，使用默认Agent"
            }
    
    def synthesize_results(self, results: Dict[str, Any]) -> str:
        """综合各Agent的结果
        
        Args:
            results: 各Agent的结果
            
        Returns:
            综合报告
        """
        prompt = f"""作为协调器，请综合以下各专家Agent的分析结果，生成一份完整的报告。

各Agent的分析结果:
"""
        for agent_name, result in results.items():
            prompt += f"\n[{agent_name}]:\n{result}\n"
        
        prompt += "\n请提供一个综合的、连贯的分析报告，整合所有专家的观点。"
        
        try:
            response = self.llm.invoke([HumanMessage(content=prompt)])
            return response.content
        except Exception as e:
            logger.error(f"结果综合失败: {e}")
            # 返回简单汇总
            summary = "多Agent协作分析结果:\n\n"
            for agent_name, result in results.items():
                summary += f"[{agent_name}]:\n{result}\n\n"
            return summary


# ============= 多Agent协作系统 =============

class MultiAgentSystem:
    """多Agent协作系统"""
    
    def __init__(self):
        """初始化多Agent系统"""
        logger.info("初始化多Agent协作系统")
        
        # 初始化专门化Agent
        self.agents = {
            "Analyzer": AnalyzerAgent(),
            "Optimizer": OptimizerAgent(),
            "Verifier": VerifierAgent(),
            "ProcessSelector": ProcessSelectorAgent(),
            "Estimator": EstimatorAgent()
        }
        
        # 初始化协调器
        self.coordinator = CoordinatorAgent()
        
        logger.info(f"已初始化 {len(self.agents)} 个专门化Agent")
    
    def process_query(self, query: str) -> str:
        """处理用户查询
        
        Args:
            query: 用户查询
            
        Returns:
            处理结果
        """
        logger.info(f"多Agent系统处理查询: {query[:50]}...")
        
        # 分析查询，确定需要的Agent
        analysis = self.coordinator.analyze_query(query)
        required_agents = analysis["agents"]
        
        logger.info(f"需要的Agent: {', '.join(required_agents)}")
        logger.info(f"原因: {analysis['reason']}")
        
        # 初始化状态
        state: AgentState = {
            "messages": [HumanMessage(content=query)],
            "current_task": query,
            "results": {},
            "next_agent": ""
        }
        
        # 依次调用所需的Agent
        for agent_name in required_agents:
            agent = self.agents.get(agent_name)
            if agent:
                state = agent.process(state)
            else:
                logger.warning(f"Agent不存在: {agent_name}")
        
        # 综合结果
        final_result = self.coordinator.synthesize_results(state["results"])
        
        logger.info("多Agent协作完成")
        return final_result
    
    def get_agent_info(self) -> List[Dict[str, str]]:
        """获取所有Agent的信息
        
        Returns:
            Agent信息列表
        """
        return [
            {
                "name": agent.name,
                "role": agent.role,
                "instructions": agent.instructions
            }
            for agent in self.agents.values()
        ]


# ============= LangGraph工作流（高级用法） =============

class LangGraphMultiAgent:
    """基于LangGraph的多Agent工作流"""
    
    def __init__(self):
        """初始化LangGraph多Agent"""
        logger.info("初始化LangGraph多Agent工作流")
        
        # 初始化Agent
        self.agents = {
            "analyzer": AnalyzerAgent(),
            "optimizer": OptimizerAgent(),
            "verifier": VerifierAgent()
        }
        
        # 构建工作流图
        self.workflow = self._build_workflow()
        logger.info("LangGraph工作流初始化完成")
    
    def _build_workflow(self) -> StateGraph:
        """构建工作流图
        
        Returns:
            工作流图
        """
        # 创建工作流
        workflow = StateGraph(AgentState)
        
        # 添加节点
        workflow.add_node("analyzer", self.agents["analyzer"].process)
        workflow.add_node("optimizer", self.agents["optimizer"].process)
        workflow.add_node("verifier", self.agents["verifier"].process)
        
        # 定义路由逻辑
        def router(state: AgentState) -> str:
            """根据状态决定下一个节点"""
            next_agent = state.get("next_agent", "")
            if next_agent:
                return next_agent
            return END
        
        # 添加边
        workflow.set_entry_point("analyzer")
        workflow.add_edge("analyzer", "optimizer")
        workflow.add_edge("optimizer", "verifier")
        workflow.add_edge("verifier", END)
        
        # 编译工作流
        return workflow.compile()
    
    def run(self, query: str) -> Dict[str, Any]:
        """运行工作流
        
        Args:
            query: 用户查询
            
        Returns:
            执行结果
        """
        logger.info(f"运行LangGraph工作流: {query[:50]}...")
        
        # 初始化状态
        initial_state: AgentState = {
            "messages": [HumanMessage(content=query)],
            "current_task": query,
            "results": {},
            "next_agent": ""
        }
        
        try:
            # 执行工作流
            final_state = self.workflow.invoke(initial_state)
            
            logger.info("LangGraph工作流执行完成")
            return final_state
            
        except Exception as e:
            logger.error(f"工作流执行失败: {e}")
            return {"error": str(e), "results": {}}
