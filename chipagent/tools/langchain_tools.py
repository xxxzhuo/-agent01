"""
基于LangChain的芯片研发工具
使用LangChain的Tool装饰器和StructuredTool
"""

from typing import Dict, Any, Optional
from langchain.tools import tool
from chipagent.logging_config import LoggerManager

logger = LoggerManager.get_logger("tools.langchain")


# ============= 芯片数据库 =============
CHIP_DATABASE = {
    "Apple M1": {
        "process": "5nm工艺，8核CPU（4性能核+4能效核），10核GPU",
        "power": "功耗范围：3.5W-15W",
        "performance": "单核性能：1730 (Geekbench)，多核性能：7700",
        "thermal": "TDP ≤ 25W"
    },
    "NVIDIA H100": {
        "process": "5nm工艺，80GB HBM3显存，12800个CUDA核心",
        "power": "最大功耗：700W",
        "performance": "FP32性能：66.9 TFLOPS，张量性能：1985 TFLOPS",
        "thermal": "工作温度范围：0-85°C"
    }
}


# ============= 基础工具 =============

@tool
def check_chip_specifications(chip_name: str, spec_type: str) -> str:
    """查询芯片的技术规格，包括工艺制程、功耗、性能参数等。
    
    Args:
        chip_name: 芯片型号名称（如 'Apple M1', 'NVIDIA H100'）
        spec_type: 要查询的规格类型，可选值：'process'(工艺), 'power'(功耗), 
                  'performance'(性能), 'thermal'(热管理), 'all'(全部)
    
    Returns:
        芯片规格信息的字符串
    """
    logger.debug(f"查询芯片规格: {chip_name}, 类型: {spec_type}")
    
    if chip_name not in CHIP_DATABASE:
        logger.warning(f"未找到芯片: {chip_name}")
        return f"未找到芯片 {chip_name}"
    
    if spec_type == "all":
        specs = CHIP_DATABASE[chip_name]
        result = f"{chip_name} 完整规格:\n"
        for key, value in specs.items():
            result += f"- {key}: {value}\n"
        return result
    
    specs = CHIP_DATABASE[chip_name]
    value = specs.get(spec_type, "未找到该规格")
    return f"{chip_name} {spec_type}: {value}"


@tool
def design_optimization(optimization_type: str, current_spec: str) -> str:
    """提供芯片设计优化建议（功耗、性能、面积、热管理等）。
    
    Args:
        optimization_type: 优化类型，可选值：'power'(功耗), 'performance'(性能), 
                          'area'(面积), 'thermal'(热管理)
        current_spec: 当前设计规格描述
    
    Returns:
        优化建议的字符串
    """
    logger.debug(f"生成优化建议: {optimization_type}")
    
    suggestions_map = {
        "power": [
            "采用动态电压频率调整(DVFS)技术",
            "实现多电压域设计，降低静态功耗",
            "优化时钟树结构，减少时钟功耗",
            "使用多阈值工艺库(MTCMOS)实现精细功耗管理",
            "增加功耗门控(Power Gating)模块"
        ],
        "performance": [
            "提高流水线深度，增加吞吐量",
            "优化分支预测算法",
            "增加一级缓存容量",
            "实现乱序执行引擎",
            "采用宽发射超标量设计"
        ],
        "area": [
            "共享功能单元，减少重复设计",
            "优化数据路径宽度",
            "采用定制化和模块化设计",
            "优化存储器配置",
            "减少冗余逻辑"
        ],
        "thermal": [
            "优化热分布，均衡热点",
            "加强散热结构和通路",
            "实现热管理控制电路",
            "优化电源分配网络",
            "采用多个功率域"
        ]
    }
    
    suggestions = suggestions_map.get(optimization_type, [])
    if not suggestions:
        return f"未知的优化类型: {optimization_type}"
    
    result = f"针对 {optimization_type} 优化的建议（当前规格: {current_spec}）:\n"
    for i, suggestion in enumerate(suggestions, 1):
        result += f"{i}. {suggestion}\n"
    
    return result


@tool
def generate_test_plan(chip_type: str, test_scope: str) -> str:
    """为芯片生成测试计划。
    
    Args:
        chip_type: 芯片类型
        test_scope: 测试范围，可选值：'unit'(单元测试), 'integration'(集成测试), 
                   'system'(系统测试), 'all'(全部)
    
    Returns:
        测试计划的字符串
    """
    logger.debug(f"生成测试计划: {chip_type}, 范围: {test_scope}")
    
    plans = {
        "unit": ["逻辑单元功能测试", "控制路径覆盖", "边界值测试"],
        "integration": ["模块接口测试", "数据流验证", "时序验证"],
        "system": ["全系统功能测试", "性能基准测试", "可靠性测试"]
    }
    
    if test_scope == "all":
        result = f"{chip_type} 完整测试计划:\n"
        for scope, items in plans.items():
            result += f"\n{scope.upper()} 测试:\n"
            for item in items:
                result += f"  - {item}\n"
        return result
    
    items = plans.get(test_scope, [])
    if not items:
        return f"未知的测试范围: {test_scope}"
    
    result = f"{chip_type} {test_scope} 测试计划:\n"
    for item in items:
        result += f"- {item}\n"
    
    return result


@tool
def verify_design(design_file: str, verification_method: str) -> str:
    """验证芯片设计的正确性。
    
    Args:
        design_file: 设计文件路径
        verification_method: 验证方法，可选值：'simulation'(仿真), 
                           'formal_verification'(形式化验证), 'emulation'(硬件仿真)
    
    Returns:
        验证步骤和结果的字符串
    """
    logger.debug(f"验证设计: {design_file}, 方法: {verification_method}")
    
    steps_map = {
        "simulation": ["创建仿真环境", "编写测试用例", "运行仿真", "分析覆盖率"],
        "formal_verification": ["定义验证属性", "运行模型检验", "验证时序", "等价性验证"],
        "emulation": ["编译HDL代码", "加载模型", "运行实时仿真", "收集波形数据"]
    }
    
    steps = steps_map.get(verification_method, [])
    if not steps:
        return f"未知的验证方法: {verification_method}"
    
    result = f"验证设计文件 {design_file} 使用 {verification_method} 方法:\n"
    for i, step in enumerate(steps, 1):
        result += f"{i}. {step}\n"
    
    return result


# ============= 高级工具 =============

@tool
def analyze_chip_architecture(chip_name: str, analysis_type: str) -> str:
    """分析芯片架构的关键特性和设计权衡。
    
    Args:
        chip_name: 芯片名称
        analysis_type: 分析类型，可选值：'performance'(性能), 'efficiency'(能效), 
                      'scalability'(可扩展性), 'design'(设计)
    
    Returns:
        分析结果的字符串
    """
    logger.debug(f"分析芯片架构: {chip_name}, 类型: {analysis_type}")
    
    analyses = {
        "performance": f"{chip_name} 的性能优化包括：高频率设计、宽指令发射、大型乱序执行窗口、高效的分支预测和缓存体系",
        "efficiency": f"{chip_name} 的能效特性包括：动态功耗管理、多个功率域、自适应电压频率调节、低静态功耗设计",
        "scalability": f"{chip_name} 的可扩展性通过：模块化设计、可选的核心配置、灵活的互连架构、可配置的缓存层级实现",
        "design": f"{chip_name} 的设计方法包括：高层综合、物理感知设计、并行验证流程、自动化的功耗分析"
    }
    
    return analyses.get(analysis_type, f"未知的分析类型: {analysis_type}")


@tool
def suggest_manufacturing_process(target_power: str, target_performance: str, volume: Optional[str] = None) -> str:
    """根据设计目标建议合适的制造工艺。
    
    Args:
        target_power: 目标功耗（低/中/高）
        target_performance: 目标性能（低/中/高）
        volume: 预期出货量（可选）
    
    Returns:
        工艺推荐的字符串
    """
    logger.debug(f"推荐工艺: 功耗目标={target_power}, 性能目标={target_performance}")
    
    suggestions = {
        ("低", "低"): {"process": "28nm或40nm", "reason": "成本效益最优"},
        ("低", "中"): {"process": "14nm或16nm", "reason": "功耗与性能的良好平衡"},
        ("低", "高"): {"process": "7nm或5nm", "reason": "需要高性能但保持低功耗"},
        ("中", "低"): {"process": "16nm或22nm", "reason": "适中功耗，成本可控"},
        ("中", "中"): {"process": "10nm或12nm", "reason": "主流工艺节点"},
        ("中", "高"): {"process": "5nm或3nm", "reason": "高性能应用"},
        ("高", "低"): {"process": "22nm或28nm", "reason": "可接受较高功耗"},
        ("高", "中"): {"process": "10nm或14nm", "reason": "性能优先"},
        ("高", "高"): {"process": "3nm", "reason": "最先进工艺"}
    }
    
    key = (target_power, target_performance)
    suggestion = suggestions.get(key, {"process": "7nm", "reason": "通用推荐"})
    
    result = f"工艺推荐:\n"
    result += f"- 推荐工艺: {suggestion['process']}\n"
    result += f"- 推荐原因: {suggestion['reason']}\n"
    result += f"- 目标功耗: {target_power}\n"
    result += f"- 目标性能: {target_performance}\n"
    if volume:
        result += f"- 预期出货量: {volume}\n"
    
    return result


@tool
def design_memory_subsystem(bandwidth_requirement: str, latency_requirement: Optional[str] = None, 
                            die_area_budget: Optional[str] = None) -> str:
    """设计芯片的内存子系统。
    
    Args:
        bandwidth_requirement: 带宽需求
        latency_requirement: 延迟要求（可选）
        die_area_budget: 芯片面积预算（可选）
    
    Returns:
        内存子系统设计方案的字符串
    """
    logger.debug(f"设计内存子系统: 带宽需求={bandwidth_requirement}")
    
    result = f"内存子系统设计方案:\n"
    result += f"- 带宽需求: {bandwidth_requirement}\n"
    result += f"- 延迟要求: {latency_requirement or '未指定'}\n"
    result += f"- 面积预算: {die_area_budget or '未指定'}\n\n"
    
    result += "推荐的内存层级结构:\n"
    memory_hierarchy = [
        {"level": "L1 Cache", "size": "32-64KB", "latency": "3-4 cycles"},
        {"level": "L2 Cache", "size": "256KB-1MB", "latency": "10-20 cycles"},
        {"level": "L3 Cache", "size": "2-32MB", "latency": "40-75 cycles"},
        {"level": "Main Memory", "size": "可扩展", "latency": "100+ cycles"}
    ]
    
    for mem in memory_hierarchy:
        result += f"  {mem['level']}: 大小={mem['size']}, 延迟={mem['latency']}\n"
    
    result += "\n优化建议:\n"
    recommendations = [
        "使用多级缓存层级优化延迟",
        "实现智能预取机制提高带宽利用率",
        "采用非对称缓存设计满足不同需求",
        "使用内存压缩技术节省带宽"
    ]
    
    for rec in recommendations:
        result += f"- {rec}\n"
    
    return result


@tool
def estimate_yield_and_cost(die_size: str, process_node: str, defect_density: Optional[str] = None) -> str:
    """估计芯片的良率和成本。
    
    Args:
        die_size: 芯片尺寸（如 '100mm²', '200mm²'）
        process_node: 工艺制程节点（如 '7nm', '5nm', '3nm'）
        defect_density: 缺陷密度（可选）
    
    Returns:
        良率和成本估算的字符串
    """
    logger.debug(f"估算成本: die_size={die_size}, process_node={process_node}")
    
    process_costs = {
        "28nm": {"per_wafer": 5000, "dies_per_wafer": 500, "yield": 0.90},
        "14nm": {"per_wafer": 8000, "dies_per_wafer": 400, "yield": 0.85},
        "7nm": {"per_wafer": 12000, "dies_per_wafer": 300, "yield": 0.80},
        "5nm": {"per_wafer": 16000, "dies_per_wafer": 250, "yield": 0.75},
        "3nm": {"per_wafer": 20000, "dies_per_wafer": 200, "yield": 0.70}
    }
    
    cost_data = process_costs.get(process_node, {"per_wafer": 10000, "dies_per_wafer": 300, "yield": 0.80})
    
    estimated_yield = cost_data["yield"]
    cost_per_die = cost_data["per_wafer"] / (cost_data["dies_per_wafer"] * estimated_yield)
    
    result = f"良率和成本估算:\n"
    result += f"- 芯片尺寸: {die_size}\n"
    result += f"- 工艺节点: {process_node}\n"
    result += f"- 估计良率: {estimated_yield * 100:.1f}%\n"
    result += f"- 每片晶圆成本: ${cost_data['per_wafer']}\n"
    result += f"- 每片晶圆芯片数: {cost_data['dies_per_wafer']}\n"
    result += f"- 估算每颗芯片成本: ${cost_per_die:.2f}\n"
    
    if defect_density:
        result += f"- 缺陷密度: {defect_density}\n"
    
    return result


# ============= 工具列表 =============

def get_all_tools():
    """获取所有工具的列表"""
    return [
        check_chip_specifications,
        design_optimization,
        generate_test_plan,
        verify_design,
        analyze_chip_architecture,
        suggest_manufacturing_process,
        design_memory_subsystem,
        estimate_yield_and_cost
    ]


def get_tool_names():
    """获取所有工具的名称"""
    return [tool.name for tool in get_all_tools()]
