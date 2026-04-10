# agents/portfolio_strategy_agent.py
import numpy as np
from google.adk.agents import Agent
from google.adk.tools import FunctionTool


def optimize_portfolio(selected_stocks: list, historical_data: dict = None) -> dict:
    """使用简单均值-方差模型计算最优权重（模拟实现）"""
    num_stocks = len(selected_stocks)
    if num_stocks == 0:
        return {"error": "没有选中的股票，无法优化"}

    weights = np.random.random(num_stocks)
    weights = weights / weights.sum()

    result = {
        "tickers": selected_stocks,
        "weights": {ticker: round(w, 4) for ticker, w in zip(selected_stocks, weights)},
        "expected_return": round(np.random.uniform(0.05, 0.15), 4),
        "expected_volatility": round(np.random.uniform(0.10, 0.25), 4),
        "sharpe_ratio": round(np.random.uniform(0.5, 2.0), 2)
    }
    return result


optimize_portfolio_tool = FunctionTool(optimize_portfolio)


def create_portfolio_strategy_agent():
    return Agent(
        name="PortfolioStrategyAgent",
        model="deepseek/deepseek-chat",
        instruction="""
        你是一位量化策略师，负责为选中的股票分配最优权重。
        你会使用均值-方差优化模型，目标是最大化夏普比率。
        最终输出一个包含各股票权重的投资组合方案。
        """,
        tools=[optimize_portfolio_tool],
        description="运用均值-方差模型计算最优权重，输出投资组合方案"
    )