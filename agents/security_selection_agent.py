# agents/security_selection_agent.py
from google.adk.agents import Agent
from google.adk.tools import FunctionTool


def evaluate_stock(ticker: str, research_findings: str) -> dict:
    """根据研究结果评估股票是否值得纳入投资组合"""
    return {
        "ticker": ticker.upper(),
        "evaluation_prompt": f"""请根据以下研究结果，对股票 {ticker} 进行筛选评估：

{research_findings}

请从价值、动量、质量三个维度进行分析，并给出最终决策（通过/拒绝）和理由。
"""
    }


# ✅ 正确的工具创建方式：使用 .create() 方法
evaluate_stock_tool = FunctionTool(evaluate_stock)


def create_security_selection_agent():
    return Agent(
        name="SecuritySelectionAgent",
        model="deepseek/deepseek-chat",  # ✅ 切换为 DeepSeek 模型
        instruction="""
        你是一位投资组合经理，负责筛选进入投资组合的股票。
        你会收到研究智能体提供的分析结果，请基于价值、动量、质量因子对每只股票进行评估。
        输出一个明确的通过/拒绝列表，并为通过的股票分配一个初步权重建议。
        """,
        tools=[evaluate_stock_tool],
        description="基于多因子模型筛选股票，输出通过/拒绝列表"
    )