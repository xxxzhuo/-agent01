# 芯片研发助手 (ChipAgent) v3.0 - LangChain版# 芯片研发助手 LangChain 重构版本








































































































































































































































































































































































**注**: 本项目基于LangChain框架重构，充分利用了LangChain生态系统的强大功能，提供更加灵活、可扩展的Agent系统。---如有问题，请联系项目维护者。## 📧 联系方式MIT License## 📄 许可证欢迎提交Issue和Pull Request！## 🤝 贡献- [ ] 添加更多专业工具- [ ] 支持流式输出- [ ] 增强LangGraph工作流（条件路由、循环等）- [ ] 添加Web界面（Gradio/Streamlit）- [ ] 实现持久化Memory（数据库存储）- [ ] 支持更多LLM提供商（Anthropic, Google等）## 📝 后续规划```echo $DEEPSEEK_API_KEY# 检查API密钥是否正确设置```bash**Q: API调用失败**```# 可以指定国内镜像或手动下载模型# 可能是sentence-transformers模型下载失败```python**Q: RAG系统初始化失败**```pip install -r requirements.txt --upgrade# 确保安装了所有依赖```bash**Q: 导入失败，提示找不到langchain**### 常见问题## 🐛 问题排查4. **缓存**: 可以保存RAG索引以加速启动3. **并发处理**: 多Agent模式可进一步优化为并行执行2. **RAG检索**: 调整`k`值来平衡检索质量和速度1. **Memory管理**: 对于长对话，使用`summary` Memory模式## 📊 性能优化建议**注意**: v3.0保留了旧版本的文件，可以并行使用。| 多Agent | 自定义协调器 | LangGraph工作流 || RAG | 自定义实现 | LangChain RAG + FAISS || Memory | 自定义Memory类 | LangChain Memory || 工具系统 | 自定义Tool类 | `@tool`装饰器 || Agent | 自定义实现 | LangChain Agent ||------|------|------------------|| 功能 | v2.0 | v3.0 (LangChain) |如果你之前使用的是v2.0版本，主要变化：## 🔄 从旧版本升级```result = system.process_query("设计高性能AI芯片的考虑因素")system = MultiAgentSystem()from chipagent.core.multi_agent_system import MultiAgentSystem```python基于LangGraph的多Agent协作：### 5. 多Agent系统 (`multi_agent_system.py`)```answer = rag.query("如何优化芯片功耗？")# 问答results = rag.search("功耗优化", k=3)# 搜索rag.add_datasheet_knowledge("/path/to/datasheet")  # 添加数据表rag.add_chip_knowledge()  # 添加预置知识rag = ChipAgentRAG()from chipagent.core.langchain_rag import ChipAgentRAG```python基于FAISS的RAG系统：### 4. LangChain RAG (`langchain_rag.py`)```memory = ChipAgentMemory(memory_type="summary")# Summary Memory (自动摘要)memory = ChipAgentMemory(memory_type="buffer")# Buffer Memoryfrom chipagent.core.langchain_memory import ChipAgentMemory```python支持多种Memory模式：### 3. LangChain Memory (`langchain_memory.py`)```    pass    # 工具实现    """查询芯片的技术规格"""def check_chip_specifications(chip_name: str, spec_type: str) -> str:@toolfrom langchain.tools import tool```python使用`@tool`装饰器定义工具：### 2. LangChain Tools (`langchain_tools.py`)```agent.reset_conversation()# 重置对话response = agent.chat("查询Apple M1芯片规格")# 对话agent = ChipAgent(use_rag=True, memory_type="buffer")# 初始化Agentfrom chipagent.core.langchain_agent import ChipAgent```python主要的Agent实现，基于LangChain的`create_openai_functions_agent`:### 1. LangChain Agent (`langchain_agent.py`)## 🔧 核心模块说明```返回完整报告   ↓协调器综合结果   ↓并行/顺序执行各专门化Agent   ↓协调器分析 → 确定需要的Agent   ↓用户查询```### 多Agent协作流程```返回结果   ↓Memory更新   ↓LLM推理生成   ↓工具选择与调用   ↓LangChain Agent   ↓RAG知识检索 (可选)   ↓用户输入```### LangChain Agent工作流## 🏗️ 架构设计| `quit` / `exit` | 退出程序 || `search <query>` | 搜索知识库 || `import <path>` | 导入数据表到知识库 || `clear` | 清空对话历史 || `stats` | 查看系统统计信息 || `tools` | 查看所有可用工具 || `multi` | 启用多Agent协作模式 ||------|------|| 命令 | 说明 |## 🎨 可用命令```3. 采用动态电压频率调整(DVFS)技术...2. 功耗优化技术：时钟门控在模块空闲时关闭时钟...1. 芯片功耗管理是现代处理器设计的关键环节...找到 3 个相关结果:🔍 搜索知识库: 功耗优化👤 你: search 功耗优化```### 搜索知识库```   文档数: 15   产品: CHIP_NAME✅ 数据表导入成功!📥 正在导入数据表: /path/to/datasheet/directory👤 你: import /path/to/datasheet/directory```### 导入数据表```[综合各专家意见的完整报告]🤖 多Agent协作结果:[Estimator]: 估算成本...[ProcessSelector]: 推荐工艺选择...[Optimizer]: 提供优化建议...[Analyzer]: 从架构角度分析...🤖 启动多Agent协作模式...请输入问题（多Agent模式）: 设计一款高性能AI芯片需要考虑哪些因素？👤 你: multi```### 多Agent协作模式```和10核GPU...Apple M1芯片采用5nm工艺，具有8核CPU（4个性能核心和4个能效核心）🤖 助手: [系统自动调用check_chip_specifications工具]⏳ 正在思考...👤 你: 查询Apple M1芯片的规格```### 基础对话## 💡 使用示例```python main.py# 或运行旧版本（兼容）python main_langchain.py# 运行LangChain版本```bash### 4. 运行程序或在代码中配置（参见 `chipagent/core/config.py`）```export DEEPSEEK_API_KEY="your-api-key"# Linux/Macset DEEPSEEK_API_KEY=your-api-key# Windows (CMD)$env:DEEPSEEK_API_KEY="your-api-key"# Windows (PowerShell)```bash设置环境变量：### 3. 配置API密钥- sentence-transformers >= 2.2.0- faiss-cpu >= 1.7.4- langgraph >= 0.2.0- langchain-community >= 0.3.0- langchain-openai >= 0.2.0- langchain >= 0.3.0主要依赖：```pip install -r requirements.txt```bash### 2. 安装依赖- pip 或其他包管理器- Python 3.9+### 1. 环境要求## 🚀 快速开始```└── README.md                      # 原版文档├── README_LANGCHAIN.md            # 本文档├── requirements.txt               # 项目依赖 (已更新)├── main.py                        # 旧版主程序（保留）├── main_langchain.py              # LangChain版主程序 (新)│       └── ...                    # 旧版工具（保留兼容）│       ├── langchain_tools.py     # LangChain Tools (新)│       ├── __init__.py│   └── tools/                     # 工具模块│   │   └── ...                    # 旧版模块（保留兼容）│   │   ├── datasheet_loader.py    # 数据表加载器│   │   ├── multi_agent_system.py  # 多Agent系统 (新)│   │   ├── langchain_rag.py       # LangChain RAG (新)│   │   ├── langchain_memory.py    # LangChain Memory (新)│   │   ├── langchain_agent.py     # LangChain Agent (新)│   │   ├── config.py              # 配置管理│   │   ├── __init__.py│   ├── core/                      # 核心模块│   ├── logging_config.py          # 日志管理│   ├── __init__.py├── chipagent/                      # 主包-agent/```## 📁 项目结构8. **estimate_yield_and_cost** - 良率和成本估算7. **design_memory_subsystem** - 内存子系统设计6. **suggest_manufacturing_process** - 工艺推荐5. **analyze_chip_architecture** - 架构分析4. **verify_design** - 设计验证3. **generate_test_plan** - 生成测试计划2. **design_optimization** - 设计优化建议1. **check_chip_specifications** - 查询芯片规格### 🔧 专业工具集- 智能知识融合- FAISS向量存储，高效检索- 支持导入PDF数据表- 预置芯片设计知识库### 📚 RAG知识增强  - Estimator: 成本估算专家  - ProcessSelector: 工艺选择专家  - Verifier: 验证和测试专家  - Optimizer: 设计优化专家  - Analyzer: 芯片架构分析专家- **多Agent协作**: 5个专门化Agent协同工作- **单Agent模式**: 智能工具调用和对话管理### 🤖 智能Agent系统- **LangGraph**: 多Agent协作工作流- **LangChain RAG**: 基于FAISS向量存储的检索增强生成- **LangChain Memory**: 支持Buffer和Summary两种记忆模式- **LangChain Tools**: 8个专业工具，使用`@tool`装饰器实现- **LangChain Agent**: 使用`create_openai_functions_agent`构建智能Agent### ✨ 基于LangChain框架## 🎯 核心特性芯片研发助手v3.0是基于**LangChain最新框架**完全重构的专业芯片设计与研发辅助系统。采用现代化的Agent架构，集成RAG知识增强、多Agent协作、工具调用等先进功能，为芯片工程师提供智能化的设计建议和技术支持。## 项目概述
## 🎉 重构概述

本项目已完全基于 **LangChain** 最新框架重构，提供更强大、更灵活的功能。

### 主要改进

✅ **LangChain 核心框架**
- 使用 LangChain Agent 框架替代自定义 Agent
- 基于 LCEL (LangChain Expression Language) 构建链
- 支持 LangChain Tools 标准接口

✅ **增强的 Memory 系统**
- 使用 LangChain Memory (ConversationBufferMemory/ConversationSummaryMemory)
- 支持多种 Memory 策略
- 更好的上下文管理

✅ **改进的 RAG 系统**
- 使用 LangChain VectorStore (FAISS)
- HuggingFace Embeddings 集成
- 标准 Retriever 接口
- 支持索引保存和加载

✅ **多 Agent 协作**
- 基于 LangGraph 的工作流
- 专门化 Agent (Analyzer, Optimizer, Verifier, etc.)
- 智能任务分配和结果综合

✅ **工具系统**
- 使用 @tool 装饰器
- 8 个专业芯片设计工具
- 自动参数验证

## 项目结构

```
-agent/
├── chipagent/
│   ├── core/
│   │   ├── langchain_agent.py       # LangChain Agent实现
│   │   ├── langchain_memory.py      # LangChain Memory实现
│   │   ├── langchain_rag.py         # LangChain RAG实现
│   │   ├── multi_agent_system.py    # 多Agent协作系统
│   │   ├── config.py                # 配置管理
│   │   └── ... (其他原有文件)
│   └── tools/
│       ├── langchain_tools.py       # LangChain Tools实现
│       └── ... (其他原有工具)
├── main_langchain.py                # LangChain版本主程序
├── main.py                          # 原版本主程序（保留）
├── requirements.txt                 # 更新的依赖
└── README_LANGCHAIN.md              # 本文档
```

## 快速开始

### 1. 安装依赖

```bash
# 升级 pip
pip install --upgrade pip

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置 API 密钥

```bash
# Linux/Mac
export DEEPSEEK_API_KEY="your-api-key"

# Windows (PowerShell)
$env:DEEPSEEK_API_KEY="your-api-key"

# Windows (CMD)
set DEEPSEEK_API_KEY=your-api-key
```

### 3. 运行程序

```bash
python main_langchain.py
```

## 核心功能

### 1. 智能对话

直接输入芯片设计相关问题，Agent 会自动选择合适的工具回答。

```
👤 你: 查询 Apple M1 芯片的全部规格

🤖 助手: (自动调用 check_chip_specifications 工具)
Apple M1 完整规格:
- process: 5nm工艺，8核CPU...
```

### 2. RAG 知识增强

系统自动使用 RAG 检索相关知识，提供更准确的答案。

```
👤 你: 什么是动态电压频率调节？

🤖 助手: (从知识库检索相关信息)
动态电压频率调节(DVFS)是一种...
```

### 3. 多 Agent 协作

输入 `multi` 启动多 Agent 协作模式，多个专家 Agent 协同工作。

```
👤 你: multi
请输入问题（多Agent模式）: 设计一个高性能低功耗的处理器

🤖 启动多Agent协作模式...
[Analyzer]: 从架构角度分析...
[Optimizer]: 功耗优化建议...
[ProcessSelector]: 推荐 7nm 工艺...
```

### 4. 数据表导入

导入 PDF 提取的数据表到知识库。

```
👤 你: import /path/to/datasheet

📥 正在导入数据表...
✅ 数据表导入成功!
```

### 5. 知识库搜索

直接搜索知识库中的内容。

```
👤 你: search 缓存设计

🔍 搜索知识库...
找到 3 个相关结果:
1. 现代处理器通常采用三级缓存层级...
```

## 可用命令

| 命令 | 说明 |
|------|------|
| `tools` | 查看所有可用工具 |
| `stats` | 查看系统统计信息 |
| `clear` | 清空对话历史 |
| `multi` | 启动多Agent协作模式 |
| `import <path>` | 导入数据表 |
| `search <query>` | 搜索知识库 |
| `quit` / `exit` | 退出程序 |

## 可用工具

1. **check_chip_specifications** - 查询芯片规格
2. **design_optimization** - 设计优化建议
3. **generate_test_plan** - 生成测试计划
4. **verify_design** - 验证设计
5. **analyze_chip_architecture** - 分析芯片架构
6. **suggest_manufacturing_process** - 推荐制造工艺
7. **design_memory_subsystem** - 设计内存子系统
8. **estimate_yield_and_cost** - 估算良率和成本

## 多 Agent 系统

系统包含 5 个专门化 Agent：

1. **Analyzer** - 芯片架构分析专家
2. **Optimizer** - 芯片优化专家
3. **Verifier** - 芯片验证专家
4. **ProcessSelector** - 制造工艺选择专家
5. **Estimator** - 成本和良率估算专家

协调器 Agent 会自动分析任务，选择合适的专家 Agent，并综合结果。

## API 使用示例

### 基本使用

```python
from chipagent.core.langchain_agent import ChipAgent

# 初始化 Agent
agent = ChipAgent(use_rag=True, memory_type="buffer")

# 对话
response = agent.chat("查询 Apple M1 的性能")
print(response)

# 清空历史
agent.reset_conversation()
```

### 多 Agent 协作

```python
from chipagent.core.multi_agent_system import MultiAgentSystem

# 初始化多 Agent 系统
multi_agent = MultiAgentSystem()

# 处理复杂查询
result = multi_agent.process_query("设计一个高性能处理器")
print(result)
```

### RAG 使用

```python
from chipagent.core.langchain_rag import ChipAgentRAG

# 初始化 RAG
rag = ChipAgentRAG()
rag.add_chip_knowledge()

# 搜索
docs = rag.search("DVFS技术", k=3)
for doc in docs:
    print(doc.page_content)

# 问答
result = rag.query("什么是动态电压频率调节？")
print(result["answer"])
```

### 自定义 Chain

```python
from chipagent.core.langchain_agent import ChipAgentWithChain

# 使用自定义 Chain 的 Agent
agent = ChipAgentWithChain(use_rag=True)

# 使用 RAG Chain
answer = agent.ask_with_rag_chain("解释芯片功耗管理")
print(answer)
```

## 配置选项

在 `chipagent/core/config.py` 中配置：

```python
class Config:
    # API 配置
    API_KEY = os.getenv("DEEPSEEK_API_KEY")
    API_BASE = "https://api.deepseek.com"
    MODEL = "deepseek-chat"
    
    # 模型参数
    TEMPERATURE = 0.7
    MAX_TOKENS = 2048
    
    # 其他配置...
```

## 依赖项

主要依赖：

- `langchain >= 0.3.0` - LangChain 核心
- `langchain-openai >= 0.2.0` - OpenAI 集成
- `langchain-community >= 0.3.0` - 社区组件
- `langgraph >= 0.2.0` - 图工作流
- `faiss-cpu >= 1.7.4` - 向量数据库
- `sentence-transformers >= 2.2.0` - 嵌入模型

## 从旧版本迁移

### 主要变化

| 旧版本 | LangChain 版本 |
|--------|----------------|
| `ChipAgent` (custom) | `ChipAgent` (LangChain) |
| `ToolManager` | LangChain Tools |
| `MemoryManager` | `ChipAgentMemory` (LangChain Memory) |
| `RAGSystem` | `ChipAgentRAG` (LangChain RAG) |
| Custom Agent | `create_openai_functions_agent` |

### 迁移步骤

1. **更新依赖**
   ```bash
   pip install -r requirements.txt
   ```

2. **更新代码**
   ```python
   # 旧版本
   from chipagent.core.agent import ChipAgent
   
   # 新版本
   from chipagent.core.langchain_agent import ChipAgent
   ```

3. **运行新程序**
   ```bash
   python main_langchain.py
   ```

## 性能优化

- **Memory**: 使用 `summary` 类型可以自动总结历史，节省 token
- **RAG**: 调整 `chunk_size` 和 `k` 参数优化检索
- **Agent**: 设置 `max_iterations` 控制最大迭代次数

## 常见问题

### Q: 如何保存和加载 RAG 索引？

```python
# 保存
agent.save_rag_index("./rag_index")

# 加载
agent.load_rag_index("./rag_index")
```

### Q: 如何使用不同的 Memory 类型？

```python
# Buffer Memory (默认)
agent = ChipAgent(memory_type="buffer")

# Summary Memory (自动总结)
agent = ChipAgent(memory_type="summary")
```

### Q: 如何添加自定义工具？

```python
from langchain.tools import tool

@tool
def my_custom_tool(param: str) -> str:
    """工具描述"""
    return f"结果: {param}"

# 添加到 Agent
agent.tools.append(my_custom_tool)
```

## 故障排除

### 问题：嵌入模型下载慢

解决：设置国内镜像或预先下载模型

```python
# 使用国内镜像
export HF_ENDPOINT=https://hf-mirror.com
```

### 问题：内存不足

解决：
- 使用 `summary` Memory 类型
- 限制 RAG 文档数量
- 调整 `max_token_limit`

### 问题：API 调用失败

解决：
- 检查 API 密钥是否正确
- 检查网络连接
- 查看日志 `logs/` 目录

## 日志

日志文件位于 `logs/` 目录：

- `chip_agent.log` - 主日志
- 自动轮转，最多保留 5 个文件
- 每个文件最大 10MB

## 贡献

欢迎提交 Issue 和 Pull Request！

## 许可证

MIT License

## 联系方式

如有问题，请提交 Issue 或联系维护者。

---

**享受基于 LangChain 的强大功能！** 🚀
