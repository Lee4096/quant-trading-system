# agents/risk_monitoring_agent.py
from google.adk.agents import Agent
from tools.risk_metrics import calculate_var_tool, calculate_max_drawdown_tool, calculate_sharpe_tool


def create_risk_monitoring_agent():
    return Agent(
        name="RiskMonitoringAgent",
        model="deepseek/deepseek-chat",
        instruction="""
        你是风险管理专家。你必须严格遵循 `risk_assessment` Skill 中定义的流程进行评估。
        Skill 流程摘要：
        1. 基于各股票历史收益率和权重计算组合日收益率序列。
        2. 调用工具计算 VaR、最大回撤、夏普比率。
        3. 检查是否超标（最大回撤<20%，VaR<5%），给出风险等级和合规结论。
        输出格式参照Skill要求。
        """,
        tools=[calculate_var_tool, calculate_max_drawdown_tool, calculate_sharpe_tool],
        description="计算 VaR、最大回撤、夏普比率，做出风控裁决（遵循risk_assessment Skill）"
    )
