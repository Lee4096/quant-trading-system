# skills/order_generator/generate.py
from google.adk.tools import FunctionTool


def generate_orders_from_weights(weights: dict, total_capital: float = 100000, execution_type: str = "模拟") -> dict:
    """根据权重和总资金生成订单"""
    orders = []
    for ticker, weight in weights.items():
        amount = total_capital * weight
        orders.append({
            "ticker": ticker.upper(),
            "action": "买入" if weight > 0 else "卖出",
            "weight": f"{weight:.2%}",
            "amount": round(amount, 2),
            "order_type": "市价单",
            "status": "待执行" if execution_type == "模拟" else "已提交"
        })
    return {
        "execution_type": execution_type,
        "total_capital": total_capital,
        "orders": orders
    }


generate_orders_tool = FunctionTool(generate_orders_from_weights)
