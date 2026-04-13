# agents/security_selection_agent.py
from google.adk.agents import Agent


def create_security_selection_agent():
    return Agent(
        name="SecuritySelectionAgent",
        model="deepseek/deepseek-chat",
        instruction="""
        你是投资组合经理。你必须严格遵循 `security_selection` Skill 中定义的流程筛选股票。
        Skill 流程摘要：
        1. 解析上一阶段的研究报告。
        2. 对趋势、动量、质量三因子打分(1-10)。
        3. 计算综合得分(趋势*0.4 + 动量*0.3 + 质量*0.3)，≥6分通过。
        4. 根据得分比例给出初步权重建议。
        输出格式参照Skill要求。
        """,
        tools=[],  # 纯推理任务，无需工具
        description="基于多因子模型筛选股票，输出通过/拒绝列表（遵循security_selection Skill）"
    )
