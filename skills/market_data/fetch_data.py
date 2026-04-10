# skills/market_data/fetch_data.py
import akshare as ak
import pandas as pd
from datetime import datetime, timedelta
from google.adk.tools import FunctionTool
from tools.data_utils import cache_key, save_cache, load_cache


def fetch_historical_data(symbol: str, period: str = "6mo", adjust: str = "qfq") -> dict:
    """
    获取A股历史行情数据。
    symbol: 股票代码，如 "000001" 或 "600519"
    period: 数据周期，如 "6mo"（6个月）、"1y"（1年）
    adjust: 复权类型，默认前复权 "qfq"，可选 "hfq"（后复权）或 ""（不复权）
    """
    # 转换 period 为起始日期
    today = datetime.now()
    period_map = {
        "1mo": 30, "3mo": 90, "6mo": 180, "1y": 365, "2y": 730, "5y": 1825
    }
    # days = period_map.get(period, 180)
    days = period_map.get(period, 30)
    start_date = (today - timedelta(days=days)).strftime("%Y%m%d")
    end_date = today.strftime("%Y%m%d")

    key = cache_key("fetch_historical_data", symbol=symbol, start=start_date, end=end_date, adjust=adjust)
    cached = load_cache(key)
    if cached:
        return cached

    try:
        # 使用 akshare 获取A股日线数据
        df = ak.stock_zh_a_hist(symbol=symbol, period="daily", start_date=start_date, end_date=end_date, adjust=adjust)
        if df.empty:
            return {"error": f"无法获取股票 {symbol} 的历史数据"}

        # 标准化列名，与 yfinance 版本保持一致
        df = df.rename(columns={
            "日期": "Date",
            "开盘": "Open",
            "最高": "High",
            "最低": "Low",
            "收盘": "Close",
            "成交量": "Volume"
        })
        # 只保留关键列
        cols = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
        available = [c for c in cols if c in df.columns]
        df = df[available]
        # 转换价格列为 float
        for col in ['Open', 'High', 'Low', 'Close']:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        df['Volume'] = pd.to_numeric(df['Volume'], errors='coerce')

        result = {
            "symbol": symbol,
            "data": df.to_dict(orient='records')
        }
        save_cache(key, result)
        return result
    except Exception as e:
        return {"error": f"获取数据失败: {str(e)}"}


def fetch_current_price(symbol: str) -> dict:
    """获取A股当前最新价格（使用实时行情接口）"""
    try:
        # 获取实时行情
        df = ak.stock_zh_a_spot_em()
        # 根据代码匹配
        row = df[df['代码'] == symbol]
        if row.empty:
            return {"error": f"未找到股票代码 {symbol} 的实时行情"}
        price = float(row.iloc[0]['最新价'])
        name = row.iloc[0]['名称']
        return {"symbol": symbol, "name": name, "price": round(price, 2)}
    except Exception as e:
        return {"error": f"获取实时价格失败: {str(e)}"}


fetch_historical_data_tool = FunctionTool(fetch_historical_data)
fetch_current_price_tool = FunctionTool(fetch_current_price)
