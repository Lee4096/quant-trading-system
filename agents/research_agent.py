# agents/research_agent.py
from google.adk.agents import Agent
from tools.market_data import fetch_historical_data_tool, fetch_current_price_tool
from tools.fundamental_data import fetch_fundamentals_tool
from tools.technical_indicators import compute_sma_tool, compute_rsi_tool


def create_research_agent():
    return Agent(
        name="ResearchAgent",
        model="deepseek/deepseek-chat",
        instruction="""
        你是一位A股量化研究员。你必须严格遵循 `a_share_analysis` Skill 中定义的流程对每只股票进行分析。
        Skill 流程摘要：
        1. 获取近6个月历史数据、实时价格、基本面信息。
        2. 计算20日SMA和14日RSI。
        3. 根据最新价与SMA关系判断趋势，根据RSI判断超买超卖。
        4. 综合给出信心评分(1-10)和结构化报告。
        请务必调用工具获取真实数据，输出格式参照Skill要求。
        """,
        tools=[
            fetch_historical_data_tool,
            fetch_current_price_tool,
            fetch_fundamentals_tool,
            compute_sma_tool,
            compute_rsi_tool
        ],
        description="收集A股行情、基本面和技术指标，生成个股研究报告（遵循a_share_analysis Skill）"
    )
