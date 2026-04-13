# agents/portfolio_strategy_agent.py
from google.adk.agents import Agent
from tools.portfolio_optimizer import optimize_mean_variance_tool


def create_portfolio_strategy_agent():
    return Agent(
        name="PortfolioStrategyAgent",
        model="deepseek/deepseek-chat",
        instruction="""
        你负责投资组合优化。你必须严格遵循 `portfolio_optimization` Skill 中定义的流程。
        Skill 流程摘要：
        1. 对通过筛选的股票获取1年历史数据，计算日收益率序列。
        2. 调用 optimize_mean_variance 工具获取最优权重。
        3. 输出优化后的权重及预期收益/风险指标。
        如果数据不足，可回退到等权分配。
        """,
        tools=[optimize_mean_variance_tool],
        description="运用均值-方差模型计算最优权重（遵循portfolio_optimization Skill）"
    )
