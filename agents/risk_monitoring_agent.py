# agents/risk_monitoring_agent.py
from google.adk.agents import Agent
from skills.risk_metrics.calculate import calculate_var_tool, calculate_max_drawdown_tool, calculate_sharpe_tool


def create_risk_monitoring_agent():
    return Agent(
        name="RiskMonitoringAgent",
        model="deepseek/deepseek-chat",
        instruction="""
        你是风险管理专家。请对投资组合进行风险评估：
        1. 获取组合的历史收益序列。
        2. 调用风险指标工具计算 VaR (95%置信)、最大回撤、年化夏普比率。
        3. 根据指标判断风险等级（低/中/高），并检查是否违反预设风控限制（例如最大回撤不超过20%）。
        如果风险过高，请提出降低风险的具体建议。
        """,
        tools=[calculate_var_tool, calculate_max_drawdown_tool, calculate_sharpe_tool],
        description="计算 VaR、最大回撤、夏普比率，做出风控裁决"
    )
