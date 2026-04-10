# agents/trade_execution_agent.py
from google.adk.agents import Agent
from google.adk.tools import FunctionTool

def generate_orders(portfolio: dict, execution_type: str = "模拟") -> dict:
    """根据投资组合方案生成交易订单"""
    orders = []
    for ticker, weight in portfolio.get("weights", {}).items():
        orders.append({
            "ticker": ticker,
            "action": "买入",
            "weight": f"{weight:.2%}",
            "order_type": "市价单",
            "status": "待执行" if execution_type == "模拟" else "已提交"
        })
    return {
        "execution_type": execution_type,
        "orders": orders,
        "total_orders": len(orders)
    }

# ✅ 正确的工具创建方式：使用 .create() 方法
generate_orders_tool = FunctionTool(generate_orders)

def create_trade_execution_agent():
    return Agent(
        name="TradeExecutionAgent",
        model="deepseek/deepseek-chat",  # ✅ 切换为 DeepSeek 模型
        instruction="""
        你是一位交易员，负责将最终的投资决策转化为可执行的交易订单。
        输出一份清晰的订单列表，包括股票代码、操作方向、权重和订单类型。
        """,
        tools=[generate_orders_tool],
        description="将最终的投资决策转化为交易订单"
    )