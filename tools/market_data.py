# tools/market_data.py
import akshare as ak
import pandas as pd
from datetime import datetime, timedelta
from google.adk.tools import FunctionTool
from tools.data_utils import cache_key, save_cache, load_cache


def fetch_historical_data(symbol: str, period: str = "6mo", adjust: str = "qfq") -> dict:
    """获取A股历史日线数据（前复权）"""
    period_map = {"1mo": 30, "3mo": 90, "6mo": 180, "1y": 365, "2y": 730}
    days = period_map.get(period, 180)
    start_date = (datetime.now() - timedelta(days=days)).strftime("%Y%m%d")
    end_date = datetime.now().strftime("%Y%m%d")

    key = cache_key("fetch_historical", symbol=symbol, start=start_date, end=end_date, adjust=adjust)
    cached = load_cache(key)
    if cached:
        return cached

    try:
        df = ak.stock_zh_a_hist(symbol=symbol, period="daily", start_date=start_date, end_date=end_date, adjust=adjust)
        if df.empty:
            return {"error": f"无法获取 {symbol} 历史数据"}
        df = df.rename(columns={"日期": "Date", "开盘": "Open", "最高": "High", "最低": "Low", "收盘": "Close",
                                "成交量": "Volume"})
        for col in ['Open', 'High', 'Low', 'Close']:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        df['Volume'] = pd.to_numeric(df['Volume'], errors='coerce')
        result = {"symbol": symbol,
                  "data": df[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']].to_dict(orient='records')}
        save_cache(key, result)
        return result
    except Exception as e:
        return {"error": str(e)}


def fetch_current_price(symbol: str) -> dict:
    """获取A股实时价格"""
    try:
        df = ak.stock_zh_a_spot_em()
        row = df[df['代码'] == symbol]
        if row.empty:
            return {"error": f"未找到 {symbol} 实时行情"}
        return {"symbol": symbol, "name": row.iloc[0]['名称'], "price": float(row.iloc[0]['最新价'])}
    except Exception as e:
        return {"error": str(e)}


fetch_historical_data_tool = FunctionTool(fetch_historical_data)
fetch_current_price_tool = FunctionTool(fetch_current_price)
