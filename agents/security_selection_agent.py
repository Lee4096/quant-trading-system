# agents/security_selection_agent.py
from google.adk.agents import Agent


def create_security_selection_agent():
    return Agent(
        name="SecuritySelectionAgent",
        model="deepseek/deepseek-chat",
        instruction="""
        你是投资组合经理，负责筛选进入投资组合的股票。
        你将收到 ResearchAgent 提供的每只股票的研究结果。
        请基于价值、动量、质量因子对每只股票进行评分（1-10分），并做出“通过”或“拒绝”的决定。
        输出一个明确的筛选列表，并为通过的股票提供初步权重建议（总和为100%）。
        """,
        tools=[],  # 筛选决策主要由 LLM 根据研究结果完成，无需额外工具
        description="基于多因子模型筛选股票，输出通过/拒绝列表"
    )
