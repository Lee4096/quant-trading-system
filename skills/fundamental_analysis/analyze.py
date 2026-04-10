# skills/fundamental_analysis/analyze.py
import akshare as ak
from google.adk.tools import FunctionTool


def analyze_fundamentals(symbol: str) -> dict:
    """获取A股公司基本面信息"""
    try:
        # 获取个股信息
        info_df = ak.stock_individual_info_em(symbol=symbol)
        info_dict = dict(zip(info_df['item'], info_df['value']))

        # 获取公司基本信息
        basic_df = ak.stock_individual_basic_info_xq(symbol=symbol)
        basic_info = {}
        if not basic_df.empty:
            for _, row in basic_df.iterrows():
                basic_info[row['item']] = row['value']

        return {
            "symbol": symbol,
            "name": info_dict.get('股票简称', 'N/A'),
            "industry": basic_info.get('行业', 'N/A'),
            "total_market_cap": info_dict.get('总市值', 'N/A'),
            "circulating_market_cap": info_dict.get('流通市值', 'N/A'),
            "pe_ratio": info_dict.get('市盈率-动态', 'N/A'),
            "pb_ratio": info_dict.get('市净率', 'N/A'),
            "listing_date": basic_info.get('上市时间', 'N/A'),
            "website": basic_info.get('公司网站', 'N/A'),
            "business_scope": basic_info.get('经营范围', '')[:500]
        }
    except Exception as e:
        return {"error": f"获取基本面信息失败: {str(e)}"}


analyze_fundamentals_tool = FunctionTool(analyze_fundamentals)
