# tools/financial_tools.py
import yfinance as yf
from google.adk.tools import FunctionTool  # 正确导入方式


def get_stock_price(ticker: str) -> dict:
    """获取指定股票的当前价格和市场状态"""
    stock = yf.Ticker(ticker)
    hist = stock.history(period="1d")
    if hist.empty:
        return {"error": f"未找到股票代码 '{ticker}' 的信息"}
    return {
        "ticker": ticker.upper(),
        "price": round(hist['Close'].iloc[-1], 2),
        "currency": "USD"
    }


def get_company_info(ticker: str) -> dict:
    """获取公司的基本信息，如行业、市值、官网等"""
    stock = yf.Ticker(ticker)
    info = stock.info
    return {
        "name": info.get('longName', 'N/A'),
        "sector": info.get('sector', 'N/A'),
        "industry": info.get('industry', 'N/A'),
        "market_cap": info.get('marketCap', 'N/A'),
        "website": info.get('website', 'N/A')
    }


def get_news_headlines(ticker: str) -> dict:
    """获取近期新闻标题，用于情绪分析"""
    stock = yf.Ticker(ticker)
    news = stock.news[:5]  # 取最近5条新闻
    headlines = [item['title'] for item in news]
    return {"ticker": ticker.upper(), "headlines": headlines}


def get_historical_data(ticker: str, period: str = "6mo") -> dict:
    """获取股票历史行情数据（最近6个月）"""
    stock = yf.Ticker(ticker)
    hist = stock.history(period=period)
    if hist.empty:
        return {"error": f"未找到股票代码 '{ticker}' 的历史数据"}
    recent = hist.tail(10)
    data = {
        "dates": recent.index.strftime('%Y-%m-%d').tolist(),
        "close": recent['Close'].round(2).tolist(),
        "volume": recent['Volume'].tolist()
    }
    return {"ticker": ticker.upper(), "historical_data": data}


# 使用 FunctionTool.create 包装函数
get_stock_price_tool = FunctionTool(get_stock_price)
get_company_info_tool = FunctionTool(get_company_info)
get_news_headlines_tool = FunctionTool(get_news_headlines)
get_historical_data_tool = FunctionTool(get_historical_data)
