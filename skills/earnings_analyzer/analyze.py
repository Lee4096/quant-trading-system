# skills/earnings_analyzer/analyze.py
from google.adk.tools import FunctionTool

def analyze_earnings(report_summary: str, ticker: str) -> dict:
    """分析上市公司财报摘要，生成分析提示"""
    return {
        "ticker": ticker.upper(),
        "analysis_prompt": f"""请作为一名专业的金融分析师，对{ticker}的以下财报摘要进行解读：

{report_summary}

请从以下几个方面进行分析：
1. 核心财务指标（营收、利润、增长率）
2. 业绩亮点
3. 潜在风险
4. 一句话总结投资建议
"""
    }

analyze_earnings_tool = FunctionTool(analyze_earnings)