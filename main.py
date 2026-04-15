# main.py
import os
import asyncio
from dotenv import load_dotenv
from google.adk.agents import SequentialAgent
from google.adk.sessions import InMemorySessionService
from google.adk.runners import Runner
from google.genai import types as genai_types

from agents.research_agent import create_research_agent
from agents.security_selection_agent import create_security_selection_agent
from agents.portfolio_strategy_agent import create_portfolio_strategy_agent
from agents.risk_monitoring_agent import create_risk_monitoring_agent
from agents.trade_execution_agent import create_trade_execution_agent
from config.strategy_loader import strategy_loader
from bot.notifier import NotifierFactory
from tools.report_generator import ReportGenerator
from tools.backtest import PredictionBacktester
from tools.report_parser import StockReportParser

load_dotenv()


async def main():
    """主工作流"""
    # 1. 读取配置
    strategy_name = os.getenv("STRATEGY", "balanced")
    stock_symbols_str = os.getenv("STOCK_SYMBOLS", "000001,600036,000858")
    stock_symbols = [s.strip() for s in stock_symbols_str.split(",") if s.strip()]
    print(f"📊 当前策略: {strategy_name}")
    print(f"📈 分析标的: {stock_symbols}")

    # 2. 创建流水线 Agent（顺序执行子 Agent）
    workflow_agent = SequentialAgent(
        name="HybridQuantWorkflow",
        sub_agents=[
            create_research_agent(),
            create_security_selection_agent(strategy_name),
            create_portfolio_strategy_agent(),
            create_risk_monitoring_agent(strategy_name),
            create_trade_execution_agent(),
        ],
        description="量化投研流水线"
    )

    # 3. 设置会话服务与 Runner
    session_service = InMemorySessionService()
    runner = Runner(
        app_name="HybridQuantApp",
        agent=workflow_agent,
        session_service=session_service
    )

    user_id = "quant_user"
    session_id = "daily_session"

    # 创建会话（若已存在则获取）
    try:
        session = await session_service.create_session(
            app_name="HybridQuantApp",
            user_id=user_id,
            session_id=session_id,
            state={}
        )
    except Exception:
        session = await session_service.get_session(
            app_name="HybridQuantApp",
            user_id=user_id,
            session_id=session_id
        )

    # 4. 构建用户查询
    stock_list_str = "、".join(stock_symbols)
    user_query = f"请分析以下股票：{stock_list_str}，并给出最终的投资组合建议。"
    user_message = genai_types.Content(
        role="user",
        parts=[genai_types.Part.from_text(text=user_query)]
    )

    print(f"🚀 启动流水线: {user_query}")

    # 5. 执行流水线并收集最终输出
    final_output_parts = []

    async for event in runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=user_message
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    print(f"📝 [Agent]: {part.text[:200]}...")
                    final_output_parts.append(part.text)

    # 6. 组装完整输出文本
    full_output_text = "\n\n".join(final_output_parts)
    print(f"\n📄 原始输出长度: {len(full_output_text)} 字符")

    # 7. 解析结构化数据
    parser = StockReportParser()
    stocks_data = parser.parse_full_output(full_output_text)

    if not stocks_data:
        print("⚠️ 未能解析出结构化数据，使用默认占位数据")
        stocks_data = [{
            "symbol": "000001",
            "name": "平安银行",
            "core_conclusion": "解析失败，请检查输出格式",
            "support": "—", "resistance": "—", "buy_zone": "—", "stop_loss": "—",
            "price": "—", "trend": "—", "rsi_status": "—",
            "main_net_inflow": "—", "flow_comment": "—",
            "news_summary": "—", "fundamental_comment": "—",
            "checklist": [], "confidence_score": 0
        }]
    else:
        print(f"✅ 成功解析 {len(stocks_data)} 只股票的结构化数据")

    # 8. 发送通知
    notifier = NotifierFactory.create_default()
    notifier.send(
        f"量化分析报告 - {strategy_name}策略",
        full_output_text[:1500] + ("..." if len(full_output_text) > 1500 else "")
    )

    # 9. 生成并保存 Markdown 报告（使用真实解析数据）
    generator = ReportGenerator()
    report_md = generator.generate_markdown_report(stocks_data)
    report_path = generator.save_report(report_md)
    print(f"📄 报告已保存: {report_path}")

    # 10. 保存预测供回测（使用解析出的评分）
    backtester = PredictionBacktester()
    for stock in stocks_data:
        backtester.save_prediction(
            stock.get("symbol", "unknown"),
            {
                "symbol": stock.get("symbol"),
                "name": stock.get("name"),
                "confidence_score": stock.get("confidence_score", 5),
                "core_conclusion": stock.get("core_conclusion", ""),
            }
        )
        print(f"💾 已保存 {stock.get('symbol')} 的预测记录")

    print("✅ 工作流执行完毕")


if __name__ == "__main__":
    asyncio.run(main())