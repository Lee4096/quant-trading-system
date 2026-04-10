# agents/research_agent.py
from google.adk.agents import Agent
from skills.market_data.fetch_data import fetch_historical_data_tool, fetch_current_price_tool
from skills.fundamental_analysis.analyze import analyze_fundamentals_tool
from skills.technical_indicators.compute import compute_sma_tool, compute_rsi_tool


def create_research_agent():
    return Agent(
        name="ResearchAgent",
        model="deepseek/deepseek-chat",
        instruction="""
        你是一位专业的A股量化研究员。请对用户提供的每一只股票（使用6位数字代码，如000001）进行深入分析：
        1. 使用 market_data 工具获取过去6个月的历史数据（前复权）和当前价格。
        2. 使用 fundamental_analysis 工具获取公司基本面信息。
        3. 使用 technical_indicators 工具计算 20 日 SMA 和 14 日 RSI。
        4. 综合以上信息，给出股票的趋势判断（上涨/下跌/震荡）、超买超卖状态，以及 1-10 的信心评分。
        请务必调用工具获取真实数据，并以结构化格式输出研究结果。
        """,
        tools=[
            fetch_historical_data_tool,
            fetch_current_price_tool,
            analyze_fundamentals_tool,
            compute_sma_tool,
            compute_rsi_tool
        ],
        description="收集A股行情、基本面和技术指标，生成个股研究报告"
    )
