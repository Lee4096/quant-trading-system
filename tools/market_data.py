# tools/market_data.py
from google.adk.tools import FunctionTool
from tools.data_provider import data_provider
from tools.data_utils import cache_key, save_cache, load_cache


def fetch_historical_data(symbol: str, period: str = "6mo", adjust: str = "qfq") -> dict:
    key = cache_key("fetch_historical", symbol=symbol, period=period, adjust=adjust)
    cached = load_cache(key)
    if cached:
        return cached

    result = data_provider.get_historical_data(symbol, period, adjust)
    if "error" not in result:
        save_cache(key, result)
    return result


def fetch_current_price(symbol: str) -> dict:
    return data_provider.get_current_price(symbol)


fetch_historical_data_tool = FunctionTool(fetch_historical_data)
fetch_current_price_tool = FunctionTool(fetch_current_price)
