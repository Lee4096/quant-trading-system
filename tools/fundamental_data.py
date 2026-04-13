# tools/fundamental_data.py
import akshare as ak
from google.adk.tools import FunctionTool


def fetch_fundamentals(symbol: str) -> dict:
    """获取A股公司基本面信息"""
    try:
        info_df = ak.stock_individual_info_em(symbol=symbol)
        info = dict(zip(info_df['item'], info_df['value']))
        basic_df = ak.stock_individual_basic_info_xq(symbol=symbol)
        basic = {}
        if not basic_df.empty:
            for _, row in basic_df.iterrows():
                basic[row['item']] = row['value']
        return {
            "symbol": symbol,
            "name": info.get('股票简称', ''),
            "industry": basic.get('行业', ''),
            "total_market_cap": info.get('总市值', ''),
            "pe_dynamic": info.get('市盈率-动态', ''),
            "pb": info.get('市净率', ''),
            "listing_date": basic.get('上市时间', '')
        }
    except Exception as e:
        return {"error": str(e)}


fetch_fundamentals_tool = FunctionTool(fetch_fundamentals)
