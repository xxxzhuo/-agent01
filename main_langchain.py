"""
芯片研发助手主程序 - 基于LangChain框架重构
交互式命令行界面
"""

import sys
from pathlib import Path
from chipagent.logging_config import LoggerManager
from chipagent.core.config import Config
from chipagent.core.langchain_agent import ChipAgent
from chipagent.core.multi_agent_system import MultiAgentSystem

logger = LoggerManager.get_logger("main")


def print_banner():
    """打印欢迎横幅"""
    banner = """
╔═══════════════════════════════════════════════╗
║     芯片研发助手 (ChipAgent) v3.0 LangChain   ║
║     Professional Chip Design Assistant       ║
╚═══════════════════════════════════════════════╝

🚀 基于 LangChain 框架重构
✨ 支持 RAG 知识增强
🤖 支持多 Agent 协作
🔧 提供 8 个专业工具

使用帮助:
  • 输入您的芯片设计相关问题
  • 输入 'multi' 使用多Agent协作模式
  • 输入 'tools' 查看可用工具列表
  • 输入 'stats' 查看系统统计信息
  • 输入 'clear' 清空对话历史
  • 输入 'import <path>' 导入数据表
  • 输入 'search <query>' 搜索知识库
  • 输入 'quit' 或 'exit' 退出程序

                                                 """
    print(banner)


def print_tools(agent: ChipAgent):
    """打印可用工具列表"""
    print("\n" + "="*60)
    print("可用的工具:")
    print("="*60)
    
    tools_info = agent.get_tools_info()
    for i, tool in enumerate(tools_info, 1):
        print(f"\n{i}. {tool['name']}")
        print(f"   描述: {tool['description']}")
        if tool['args']:
            print(f"   参数: {list(tool['args'].keys())}")
    
    print("\n" + "="*60)


def print_stats(agent: ChipAgent):
    """打印系统统计信息"""
    stats = agent.get_stats()
    
    print("\n" + "="*60)
    print("系统统计信息:")
    print("="*60)
    print(f"模型: {stats['model']}")
    print(f"工具数量: {stats['tools_count']}")
    print(f"对话消息数: {stats['memory_messages']}")
    print(f"Memory类型: {stats['memory_type']}")
    print(f"RAG启用: {'是' if stats['rag_enabled'] else '否'}")
    
    if 'rag_stats' in stats:
        rag_stats = stats['rag_stats']
        print(f"\nRAG统计:")
        print(f"  文档数: {rag_stats['documents_count']}")
        print(f"  向量数: {rag_stats.get('vector_count', '未知')}")
    
    print("="*60 + "\n")


def handle_import_datasheet(agent: ChipAgent, path: str):
    """处理数据表导入"""
    if not path:
        print("❌ 请提供数据表目录路径")
        return
    
    datasheet_path = Path(path.strip())
    if not datasheet_path.exists():
        print(f"❌ 路径不存在: {path}")
        return
    
    print(f"📥 正在导入数据表: {path}")
    result = agent.add_datasheet(str(datasheet_path))
    
    if result.get("status") == "success":
        print(f"✅ 数据表导入成功!")
        print(f"   产品: {result.get('product', '未知')}")
        print(f"   文档数: {result.get('documents_added', 0)}")
    else:
        print(f"❌ 数据表导入失败: {result.get('error', '未知错误')}")


def handle_search_knowledge(agent: ChipAgent, query: str):
    """处理知识库搜索"""
    if not query:
        print("❌ 请提供搜索查询")
        return
    
    print(f"🔍 搜索知识库: {query}")
    results = agent.search_knowledge(query.strip(), k=3)
    
    if not results:
        print("没有找到相关结果")
        return
    
    print(f"\n找到 {len(results)} 个相关结果:\n")
    for i, doc in enumerate(results, 1):
        print(f"{i}. {doc['content'][:200]}...")
        if doc.get('metadata'):
            print(f"   来源: {doc['metadata']}")
        print()


def main():
    """主程序"""
    logger.info("启动芯片研发助手 (LangChain版)")
    
    try:
        # 打印欢迎信息
        print_banner()
        
        # 初始化Agent
        print("⏳ 正在初始化系统...")
        agent = ChipAgent(use_rag=True, memory_type="buffer", verbose=False)
        print("✅ 系统初始化完成！\n")
        
        # 初始化多Agent系统（按需）
        multi_agent_system = None
        
        # 主对话循环
        while True:
            try:
                # 获取用户输入
                user_input = input("👤 你: ").strip()
                
                if not user_input:
                    continue
                
                # 处理特殊命令
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("\n👋 感谢使用芯片研发助手，再见！")
                    logger.info("用户正常退出")
                    break
                
                elif user_input.lower() == 'tools':
                    print_tools(agent)
                    continue
                
                elif user_input.lower() == 'stats':
                    print_stats(agent)
                    continue
                
                elif user_input.lower() == 'clear':
                    agent.reset_conversation()
                    print("✅ 对话历史已清空\n")
                    continue
                
                elif user_input.lower().startswith('import '):
                    path = user_input[7:]
                    handle_import_datasheet(agent, path)
                    continue
                
                elif user_input.lower().startswith('search '):
                    query = user_input[7:]
                    handle_search_knowledge(agent, query)
                    continue
                
                elif user_input.lower() == 'multi':
                    # 多Agent协作模式
                    query = input("请输入问题（多Agent模式）: ").strip()
                    if not query:
                        continue
                    
                    print("\n🤖 启动多Agent协作模式...")
                    
                    # 初始化多Agent系统（如果还没有）
                    if multi_agent_system is None:
                        print("⏳ 正在初始化多Agent系统...")
                        multi_agent_system = MultiAgentSystem()
                        print("✅ 多Agent系统初始化完成\n")
                    
                    # 处理查询
                    logger.info(f"多Agent模式: {query[:50]}...")
                    result = multi_agent_system.process_query(query)
                    
                    print(f"\n🤖 多Agent协作结果:\n")
                    print(result)
                    print()
                    continue
                
                # 普通对话
                logger.info(f"用户输入: {user_input[:50]}...")
                print("\n⏳ 正在思考...")
                
                response = agent.chat(user_input, use_rag=True)
                
                print(f"\n🤖 助手: {response}\n")
                
            except KeyboardInterrupt:
                print("\n\n⚠️  检测到中断信号")
                confirm = input("确定要退出吗? (y/n): ").strip().lower()
                if confirm in ['y', 'yes']:
                    print("\n👋 再见！")
                    break
                else:
                    print("继续对话...\n")
                    continue
            
            except Exception as e:
                logger.error(f"处理用户输入时出错: {e}", exc_info=True)
                print(f"\n❌ 发生错误: {str(e)}\n")
                print("请重试或输入 'quit' 退出\n")
                continue
    
    except Exception as e:
        logger.error(f"程序初始化失败: {e}", exc_info=True)
        print(f"\n❌ 启动失败: {str(e)}")
        print("请检查配置和依赖是否正确安装")
        sys.exit(1)


if __name__ == "__main__":
    main()
