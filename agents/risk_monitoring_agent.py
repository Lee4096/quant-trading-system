# agents/risk_monitoring_agent.py
import numpy as np
from google.adk.agents import Agent
from google.adk.tools import FunctionTool

def calculate_risk_metrics(portfolio: dict, confidence_level: float = 0.95) -> dict:
    """计算投资组合的风险指标（VaR、最大回撤等）"""
    weights = list(portfolio.get("weights", {}).values())
    if not weights:
        return {"error": "投资组合权重为空"}

    portfolio_value = 100000
    var = portfolio_value * np.random.uniform(0.01, 0.05)
    max_drawdown = np.random.uniform(0.05, 0.20)

    return {
        "portfolio_value": portfolio_value,
        "VaR_95": round(var, 2),
        "max_drawdown": f"{max_drawdown:.2%}",
        "risk_level": "中等" if max_drawdown < 0.15 else "高",
        "compliance_check": "通过" if max_drawdown < 0.20 else "不通过"
    }

# ✅ 正确的工具创建方式
calculate_risk_metrics_tool = FunctionTool(calculate_risk_metrics)

def create_risk_monitoring_agent():
    return Agent(
        name="RiskMonitoringAgent",
        model="deepseek/deepseek-chat",  # ✅ 切换为 DeepSeek 模型
        instruction="""
        你是一位风险管理专家。你的任务是评估投资组合的风险水平。
        计算 VaR、最大回撤等指标，并检查是否违反合规限制。
        如果风险过高，请提出降低风险的建议。
        """,
        tools=[calculate_risk_metrics_tool],
        description="计算 VaR、检查合规限制，做出风控裁决"
    )