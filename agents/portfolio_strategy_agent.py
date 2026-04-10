# agents/portfolio_strategy_agent.py
from google.adk.agents import Agent
from skills.portfolio_optimizer.optimize import optimize_mean_variance_tool, optimize_risk_parity_tool


def create_portfolio_strategy_agent():
    return Agent(
        name="PortfolioStrategyAgent",
        model="deepseek/deepseek-chat",
        instruction="""
        你负责为筛选通过的股票计算最优投资权重。
        你会收到每只股票的历史收益数据，然后调用 portfolio_optimizer 工具执行均值-方差优化。
        最终输出一个包含各股票精确权重的投资组合方案。
        """,
        tools=[optimize_mean_variance_tool, optimize_risk_parity_tool],
        description="运用均值-方差模型计算最优权重，输出投资组合方案"
    )
