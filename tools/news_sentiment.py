# tools/news_sentiment.py
import akshare as ak
from google.adk.tools import FunctionTool


def fetch_news_sentiment(keyword: str, limit: int = 10) -> dict:
    """获取相关新闻并返回标题摘要（情感分析可后续结合LLM）"""
    try:
        df = ak.stock_news_em(keyword=keyword)
        if df.empty:
            return {"error": "无相关新闻"}
        recent = df.head(limit)
        news_list = recent[["新闻标题", "发布时间", "新闻来源"]].to_dict(orient="records")
        return {"keyword": keyword, "news_count": len(news_list), "news": news_list}
    except Exception as e:
        return {"error": str(e)}


fetch_news_sentiment_tool = FunctionTool(fetch_news_sentiment)
