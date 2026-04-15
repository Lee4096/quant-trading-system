# tools/money_flow.py
import akshare as ak
from google.adk.tools import FunctionTool


def fetch_money_flow(symbol: str, days: int = 5) -> dict:
    """获取个股近N日主力资金流向"""
    try:
        market = "sh" if symbol.startswith(("6", "5")) else "sz"
        df = ak.stock_individual_fund_flow(stock=symbol, market=market)
        if df.empty:
            return {"error": "无资金流数据"}
        recent = df.tail(days).copy()
        recent["日期"] = recent["日期"].astype(str)
        summary = {
            "recent_flow": recent[
                ["日期", "主力净流入-净额", "超大单净流入-净额", "大单净流入-净额"]
            ].to_dict(orient="records"),
            "total_main_net": float(recent["主力净流入-净额"].sum()),
        }
        return summary
    except Exception as e:
        return {"error": str(e)}


fetch_money_flow_tool = FunctionTool(fetch_money_flow)
