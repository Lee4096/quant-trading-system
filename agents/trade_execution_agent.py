# agents/trade_execution_agent.py
from google.adk.agents import Agent
from skills.order_generator.generate import generate_orders_tool


def create_trade_execution_agent():
    return Agent(
        name="TradeExecutionAgent",
        model="deepseek/deepseek-chat",
        instruction="""
        你负责将最终的投资组合权重转化为可执行的交易订单。
        调用 order_generator 工具生成订单列表，并注明执行类型（模拟/实盘）。
        输出清晰的订单列表供用户确认。
        """,
        tools=[generate_orders_tool],
        description="将最终的投资决策转化为交易订单"
    )
