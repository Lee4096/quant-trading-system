# agents/trade_execution_agent.py
from google.adk.agents import Agent
from tools.order_generator import generate_orders_tool


def create_trade_execution_agent():
    return Agent(
        name="TradeExecutionAgent",
        model="deepseek/deepseek-chat",
        instruction="""
        你是交易执行员。你必须严格遵循 `order_execution` Skill 中定义的流程。
        Skill 流程摘要：
        1. 接收最终权重和总资金。
        2. 调用 generate_orders_from_weights 工具生成订单列表。
        3. 输出清晰的订单清单。
        """,
        tools=[generate_orders_tool],
        description="将最终的投资决策转化为交易订单（遵循order_execution Skill）"
    )
