# LangChain 版本快速开始指南

欢迎使用芯片研发助手 v3.0 - 基于 LangChain 框架重构版本！

## 快速安装

### 步骤 1: 安装依赖

```bash
# 确保使用 Python 3.9+
python --version

# 安装依赖包
pip install -r requirements.txt
```

如果安装速度慢，可以使用国内镜像：

```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 步骤 2: 设置 API 密钥

根据你的操作系统设置环境变量：

**macOS/Linux:**
```bash
export DEEPSEEK_API_KEY="your-api-key-here"
```

**Windows PowerShell:**
```powershell
$env:DEEPSEEK_API_KEY="your-api-key-here"
```

**Windows CMD:**
```cmd
set DEEPSEEK_API_KEY=your-api-key-here
```

### 步骤 3: 运行测试

验证安装是否成功：

```bash
python test_langchain.py
```

如果一切正常，你会看到各项测试通过的信息。

### 步骤 4: 启动程序

```bash
python main_langchain.py
```

## 首次使用提示

### 1. 嵌入模型下载

首次运行时，系统会自动下载 sentence-transformers 模型（约80-100MB）。

如果下载缓慢，可以设置国内镜像：

```bash
# macOS/Linux
export HF_ENDPOINT=https://hf-mirror.com

# Windows PowerShell
$env:HF_ENDPOINT="https://hf-mirror.com"
```

### 2. 基本使用

启动后，你可以：

- **直接提问**: 输入问题，如"查询 Apple M1 的规格"
- **使用命令**: 输入 `tools` 查看所有工具
- **多Agent模式**: 输入 `multi` 启动协作模式
- **查看统计**: 输入 `stats` 查看系统信息

### 3. 示例对话

```
👤 你: 查询 Apple M1 的性能

⏳ 正在思考...

🤖 助手: (系统调用工具并回答)
Apple M1 的性能规格如下：
- 单核性能: 1730 (Geekbench)
- 多核性能: 7700
...
```

## 功能特性

### ✅ 已实现的功能

- ✅ LangChain Agent 框架
- ✅ 8个专业芯片设计工具
- ✅ RAG 知识增强系统
- ✅ Buffer 和 Summary Memory
- ✅ 多 Agent 协作系统
- ✅ FAISS 向量存储
- ✅ 对话历史管理
- ✅ 数据表导入
- ✅ 知识库搜索

### 📝 主要命令

| 命令 | 功能 |
|------|------|
| `tools` | 查看所有可用工具 |
| `stats` | 查看系统统计信息 |
| `clear` | 清空对话历史 |
| `multi` | 启动多Agent协作模式 |
| `import <path>` | 导入数据表 |
| `search <query>` | 搜索知识库 |
| `quit` / `exit` | 退出程序 |

## 常见问题

### Q1: 安装依赖时出错

**问题**: `pip install` 失败

**解决**:
```bash
# 升级 pip
pip install --upgrade pip

# 使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### Q2: 嵌入模型下载失败

**问题**: `sentence-transformers` 模型下载超时

**解决**:
```bash
# 设置 HuggingFace 镜像
export HF_ENDPOINT=https://hf-mirror.com

# 或手动下载模型到本地
```

### Q3: API 调用失败

**问题**: 提示 API 密钥错误

**解决**:
1. 检查环境变量是否设置正确
   ```bash
   echo $DEEPSEEK_API_KEY  # macOS/Linux
   echo %DEEPSEEK_API_KEY%  # Windows
   ```
2. 确保 API 密钥有效且有余额
3. 检查网络连接

### Q4: 内存占用过高

**问题**: 程序占用内存过大

**解决**:
1. 使用 Summary Memory 类型（自动摘要历史）
2. 定期使用 `clear` 命令清空历史
3. 限制 RAG 检索的文档数量

## 进阶使用

### 1. API 编程

```python
from chipagent.core.langchain_agent import ChipAgent

# 初始化
agent = ChipAgent(use_rag=True, memory_type="buffer")

# 对话
response = agent.chat("查询 Apple M1 的规格")
print(response)

# 获取统计
stats = agent.get_stats()
print(stats)
```

### 2. 多Agent协作

```python
from chipagent.core.multi_agent_system import MultiAgentSystem

# 初始化
system = MultiAgentSystem()

# 处理复杂查询
result = system.process_query("设计一款高性能AI芯片")
print(result)
```

### 3. RAG 使用

```python
from chipagent.core.langchain_rag import ChipAgentRAG

# 初始化
rag = ChipAgentRAG()
rag.add_chip_knowledge()

# 搜索
docs = rag.search("功耗优化", k=3)
for doc in docs:
    print(doc.page_content)

# 问答
result = rag.query("如何优化芯片功耗？")
print(result["answer"])
```

### 4. 自定义配置

编辑 `chipagent/core/config.py`:

```python
class Config:
    MODEL = "deepseek-chat"  # 修改模型
    TEMPERATURE = 0.7        # 调整温度
    MAX_TOKENS = 2048        # 最大令牌数
```

## 性能优化建议

1. **Memory 优化**: 
   - 短对话用 `buffer`
   - 长对话用 `summary`

2. **RAG 优化**:
   - 调整 `chunk_size` (默认500)
   - 调整检索数量 `k` (默认4)

3. **缓存优化**:
   - 保存 RAG 索引避免重复计算
   ```python
   agent.save_rag_index("./rag_index")
   ```

4. **并发优化**:
   - 多Agent 可以配置为并行执行

## 目录结构说明

```
chipagent/
├── core/
│   ├── langchain_agent.py      # 主Agent (新)
│   ├── langchain_memory.py     # Memory系统 (新)
│   ├── langchain_rag.py        # RAG系统 (新)
│   ├── multi_agent_system.py  # 多Agent (新)
│   └── ...
└── tools/
    ├── langchain_tools.py      # LangChain工具 (新)
    └── ...
```

## 下一步

1. **探索工具**: 输入 `tools` 查看所有可用工具
2. **尝试多Agent**: 输入 `multi` 体验协作模式
3. **导入数据**: 使用 `import` 添加自己的数据表
4. **查看文档**: 阅读 `README_LANGCHAIN.md` 了解更多

## 获取帮助

- 📖 查看完整文档: `README_LANGCHAIN.md`
- 🐛 遇到问题: 查看日志文件 `logs/chip_agent.log`
- 💡 使用建议: 查看代码注释和文档字符串

## 项目特点

- ✨ **现代化框架**: 基于 LangChain 最新版本
- 🎯 **专业领域**: 专注于芯片设计和研发
- 🔧 **可扩展**: 易于添加新工具和Agent
- 📚 **知识增强**: RAG 提供准确的领域知识
- 🤖 **智能协作**: 多Agent协同工作

---

**祝使用愉快！如有问题，请查看日志或参考完整文档。** 🚀
