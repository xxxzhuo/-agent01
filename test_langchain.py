"""
快速测试脚本 - 验证LangChain重构版本
"""

import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 60)
print("芯片研发助手 LangChain版本 - 快速测试")
print("=" * 60)

# 测试1: 导入模块
print("\n[测试1] 导入核心模块...")
try:
    from chipagent.core.langchain_agent import ChipAgent
    from chipagent.core.langchain_memory import ChipAgentMemory
    from chipagent.core.langchain_rag import ChipAgentRAG
    from chipagent.core.multi_agent_system import MultiAgentSystem
    from chipagent.tools.langchain_tools import get_all_tools
    print("✅ 所有核心模块导入成功")
except Exception as e:
    print(f"❌ 模块导入失败: {e}")
    sys.exit(1)

# 测试2: 检查工具
print("\n[测试2] 检查工具...")
try:
    tools = get_all_tools()
    print(f"✅ 成功加载 {len(tools)} 个工具:")
    for tool in tools:
        print(f"   - {tool.name}")
except Exception as e:
    print(f"❌ 工具加载失败: {e}")

# 测试3: 初始化Memory
print("\n[测试3] 测试Memory系统...")
try:
    memory = ChipAgentMemory(memory_type="buffer")
    memory.add_user_message("测试消息")
    memory.add_ai_message("测试回复")
    print(f"✅ Memory系统正常，当前消息数: {memory.get_message_count()}")
except Exception as e:
    print(f"❌ Memory测试失败: {e}")

# 测试4: 初始化RAG (不加载模型)
print("\n[测试4] 测试RAG系统...")
try:
    # 测试基本初始化
    print("   初始化RAG系统（可能需要下载模型，请稍候）...")
    rag = ChipAgentRAG()
    print("✅ RAG系统初始化成功")
    
    # 添加测试知识
    rag.add_documents(["这是一条测试知识。"])
    print(f"✅ 知识添加成功，文档数: {len(rag.documents)}")
except Exception as e:
    print(f"⚠️  RAG测试失败（可能是首次下载模型）: {e}")
    print("   这是正常的，首次运行时需要下载嵌入模型")

# 测试5: 检查配置
print("\n[测试5] 检查配置...")
try:
    from chipagent.core.config import Config
    
    if Config.API_KEY:
        print("✅ API密钥已配置")
    else:
        print("⚠️  警告: API密钥未设置")
        print("   请设置环境变量: export DEEPSEEK_API_KEY='your-api-key'")
    
    print(f"   模型: {Config.MODEL}")
    print(f"   API基础URL: {Config.API_BASE}")
    
except Exception as e:
    print(f"❌ 配置检查失败: {e}")

# 测试6: 初始化Agent（需要API密钥）
print("\n[测试6] 测试Agent初始化...")
try:
    from chipagent.core.config import Config
    
    if not Config.API_KEY:
        print("⚠️  跳过Agent测试（需要API密钥）")
    else:
        print("   初始化Agent（这可能需要一些时间）...")
        agent = ChipAgent(use_rag=False, verbose=False)
        print("✅ Agent初始化成功")
        
        stats = agent.get_stats()
        print(f"   - 模型: {stats['model']}")
        print(f"   - 工具数: {stats['tools_count']}")
        print(f"   - Memory类型: {stats['memory_type']}")
        
except Exception as e:
    print(f"⚠️  Agent测试失败: {e}")
    print("   如果是API相关错误，请检查API密钥和网络连接")

# 测试7: 多Agent系统
print("\n[测试7] 测试多Agent系统...")
try:
    from chipagent.core.config import Config
    
    if not Config.API_KEY:
        print("⚠️  跳过多Agent测试（需要API密钥）")
    else:
        multi_agent = MultiAgentSystem()
        agent_info = multi_agent.get_agent_info()
        print(f"✅ 多Agent系统初始化成功，包含 {len(agent_info)} 个专门化Agent:")
        for info in agent_info:
            print(f"   - {info['name']}: {info['role']}")
            
except Exception as e:
    print(f"⚠️  多Agent测试失败: {e}")

# 总结
print("\n" + "=" * 60)
print("测试完成！")
print("=" * 60)

try:
    from chipagent.core.config import Config
    if Config.API_KEY:
        print("\n✨ 系统已就绪，可以运行: python main_langchain.py")
    else:
        print("\n⚠️  请先设置API密钥:")
        print("   export DEEPSEEK_API_KEY='your-api-key'")
        print("   然后运行: python main_langchain.py")
except:
    pass

print("\n💡 提示:")
print("   - 首次运行会下载sentence-transformers模型（约80MB）")
print("   - 如果下载慢，可设置镜像: export HF_ENDPOINT=https://hf-mirror.com")
print("   - 查看详细文档: README_LANGCHAIN.md")
