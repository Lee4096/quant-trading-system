# agents/research_agent.py
from google.adk.agents import Agent
from tools.financial_tools import (
    get_stock_price_tool,
    get_company_info_tool,
    get_news_headlines_tool,
    get_historical_data_tool
)

# 导入 Skill 工具
try:
    from skills.earnings_analyzer.analyze import analyze_earnings_tool
except ImportError:
    analyze_earnings_tool = None

def create_research_agent():
    tools_list = [
        get_stock_price_tool,
        get_company_info_tool,
        get_news_headlines_tool,
        get_historical_data_tool
    ]
    if analyze_earnings_tool:
        tools_list.append(analyze_earnings_tool)

    return Agent(
        name="ResearchAgent",
        model="deepseek/deepseek-chat",  # 切换为 DeepSeek 模型
        instruction="""
        你是一位专业的投资研究分析师。
        你的任务是收集全面的市场数据，包括股价、公司基本面、近期新闻和历史行情。
        基于这些信息，形成一个清晰的投资论点，并输出候选股票及其确信度评分（1-10分）。
        请务必调用工具获取真实数据，不要编造信息。
        """,
        tools=tools_list,
        description="收集市场数据、新闻情绪和财报信息，形成投资论点"
    )