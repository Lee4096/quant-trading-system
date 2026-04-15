# agents/security_selection_agent.py
from google.adk.agents import Agent
from config.strategy_loader import strategy_loader


def create_security_selection_agent(strategy_name: str = "balanced"):
    config = strategy_loader.load_strategy(strategy_name)
    weights = config["factor_weights"]
    threshold = config["pass_threshold"]

    instruction = f"""
你是投资组合经理。你必须严格遵循 `security_selection` Skill 中定义的流程筛选股票。
Skill 流程摘要：
1. 解析上一阶段的研究报告。
2. 对趋势、动量、质量三因子打分(1-10)。
3. 计算综合得分(趋势*{weights['trend']} + 动量*{weights['momentum']} + 质量*{weights['quality']})，≥{threshold}分通过。
4. 根据得分比例给出初步权重建议。
输出格式参照Skill要求。

当前使用策略: {config['name']} - {config['description']}
    """
    return Agent(
        name="SecuritySelectionAgent",
        model="deepseek/deepseek-chat",
        instruction=instruction,
        tools=[],
        description=f"基于{config['name']}筛选股票",
    )
