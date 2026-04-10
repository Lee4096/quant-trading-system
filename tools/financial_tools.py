# tools/financial_tools.py
import akshare as ak
import pandas as pd
from datetime import datetime, timedelta
from google.adk.tools import FunctionTool


def get_stock_price(ticker: str) -> dict:
    """使用 akshare 获取指定股票的当前价格和市场状态"""
    try:
        # 获取美股实时行情（包含最新价）
        spot_df = ak.stock_us_spot()
        # 筛选对应代码的行（代码列通常为大写，且不含后缀）
        stock_row = spot_df[spot_df['代码'] == ticker.upper()]
        if stock_row.empty:
            return {"error": f"未找到股票代码 '{ticker}' 的信息"}
        price = round(stock_row['最新价'].iloc[0], 2)
        return {
            "ticker": ticker.upper(),
            "price": price,
            "currency": "USD"
        }
    except Exception as e:
        return {"error": f"获取价格失败: {str(e)}"}


def get_company_info(ticker: str) -> dict:
    """使用 akshare 获取公司的基本信息，如名称、市值、行业等"""
    try:
        # 从实时行情中提取公司信息
        spot_df = ak.stock_us_spot()
        stock_row = spot_df[spot_df['代码'] == ticker.upper()]
        if stock_row.empty:
            return {"error": f"未找到股票代码 '{ticker}' 的信息"}
        
        # 提取可用字段
        name = stock_row['名称'].iloc[0] if '名称' in stock_row.columns else 'N/A'
        market_cap = stock_row['总市值'].iloc[0] if '总市值' in stock_row.columns else 'N/A'
        # 行业信息在实时行情中通常没有，尝试从财务指标接口获取
        sector = 'N/A'
        industry = 'N/A'
        try:
            # 尝试获取财务指标（可能包含行业）
            financial = ak.stock_us_financial_indicator(symbol=ticker.upper())
            if not financial.empty:
                # 假设财务指标中有 '行业' 列（实际列名可能不同）
                if '行业' in financial.columns:
                    sector = financial['行业'].iloc[0]
                if '细分行业' in financial.columns:
                    industry = financial['细分行业'].iloc[0]
        except:
            pass
        
        return {
            "name": name,
            "sector": sector,
            "industry": industry,
            "market_cap": market_cap,
            "website": "N/A"  # akshare 暂无官网信息
        }
    except Exception as e:
        return {"error": f"获取公司信息失败: {str(e)}"}


def get_news_headlines(ticker: str) -> dict:
    """使用 akshare 获取近期新闻标题（通过东方财富美股个股新闻）"""
    try:
        # 东方财富美股个股新闻接口
        news_df = ak.stock_news_em(symbol=ticker.upper())
        if news_df.empty:
            return {"ticker": ticker.upper(), "headlines": []}
        # 取前5条新闻标题
        headlines = news_df['新闻标题'].head(5).tolist()
        return {"ticker": ticker.upper(), "headlines": headlines}
    except Exception as e:
        # 如果接口不可用，返回空列表并附带错误信息（不中断流程）
        return {"ticker": ticker.upper(), "headlines": [], "error": str(e)}


def get_historical_data(ticker: str, period: str = "6mo") -> dict:
    """使用 akshare 获取股票历史行情数据（最近6个月）"""
    try:
        # 计算起始日期（6个月前）
        end_date = datetime.now()
        if period == "6mo":
            start_date = end_date - timedelta(days=180)
        elif period == "1y":
            start_date = end_date - timedelta(days=365)
        else:
            start_date = end_date - timedelta(days=180)  # 默认6个月
        
        start_str = start_date.strftime("%Y%m%d")
        end_str = end_date.strftime("%Y%m%d")
        
        # 获取历史数据
        hist_df = ak.stock_us_hist(
            symbol=ticker.upper(),
            period="daily",
            start_date=start_str,
            end_date=end_str,
            adjust="qfq"  # 前复权
        )
        
        if hist_df.empty:
            return {"error": f"未找到股票代码 '{ticker}' 的历史数据"}
        
        # 取最近10个交易日
        recent = hist_df.tail(10)
        # 转换日期格式
        dates = recent['日期'].dt.strftime('%Y-%m-%d').tolist()
        close = recent['收盘'].round(2).tolist()
        volume = recent['成交量'].tolist()
        
        return {
            "ticker": ticker.upper(),
            "historical_data": {
                "dates": dates,
                "close": close,
                "volume": volume
            }
        }
    except Exception as e:
        return {"error": f"获取历史数据失败: {str(e)}"}


# 使用 FunctionTool 包装函数
get_stock_price_tool = FunctionTool(get_stock_price)
get_company_info_tool = FunctionTool(get_company_info)
get_news_headlines_tool = FunctionTool(get_news_headlines)
get_historical_data_tool = FunctionTool(get_historical_data)