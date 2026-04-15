# agents/research_agent.py
from google.adk.agents import Agent
from tools.market_data import fetch_historical_data_tool, fetch_current_price_tool
from tools.fundamental_data import fetch_fundamentals_tool
from tools.technical_indicators import compute_sma_tool, compute_rsi_tool
from tools.money_flow import fetch_money_flow_tool
from tools.news_sentiment import fetch_news_sentiment_tool


def create_research_agent():
    return Agent(
        name="ResearchAgent",
        model="deepseek/deepseek-chat",
        instruction="""
你是一位A股量化研究员。你必须严格遵循 `a_share_analysis` Skill 中定义的流程对每只股票进行分析。

Skill 流程摘要：
1. 获取近6个月历史数据、实时价格、基本面信息。
2. 计算20日SMA和14日RSI。
3. 获取近5日主力资金流向。
4. 获取相关新闻舆情摘要。
5. 根据最新价与SMA关系判断趋势，根据RSI判断超买超卖，结合资金面和舆情。
6. 综合给出信心评分(1-10)和结构化报告。

输出格式必须严格按照 Skill 中规定的章节结构：一句话核心结论、精确点位参考、技术面分析、资金面分析、舆情摘要、基本面简评、操作检查清单、综合评分。

请务必调用工具获取真实数据，输出必须包含上述所有章节，不可遗漏。
        """,
        tools=[
            fetch_historical_data_tool,
            fetch_current_price_tool,
            fetch_fundamentals_tool,
            compute_sma_tool,
            compute_rsi_tool,
            fetch_money_flow_tool,
            fetch_news_sentiment_tool,
        ],
        description="收集A股行情、基本面、资金流、舆情和技术指标，生成结构化研究报告",
    )
