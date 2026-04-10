# main.py
import os
import asyncio
import uuid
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

load_dotenv()


def create_trading_workflow():
    return SequentialAgent(
        name="TradingWorkflow",
        sub_agents=[
            create_research_agent(),
            create_security_selection_agent(),
            create_portfolio_strategy_agent(),
            create_risk_monitoring_agent(),
            create_trade_execution_agent()
        ],
        description="一个从研究到交易执行的全流程自动化量化投资系统"
    )


async def main():
    workflow_agent = create_trading_workflow()
    session_service = InMemorySessionService()
    app_name = "QuantTradingApp"
    user_id = "quant_user"
    session_id = "trading_session"

    # 使用 Runner 前先显式创建 Session
    try:
        await session_service.create_session(
            app_name=app_name,
            user_id=user_id,
            session_id=session_id,
        )
        print(f"✅ 会话 '{session_id}' 创建成功")
    except Exception as e:
        print(f"⚠️ 会话可能已存在，继续执行: {e}")

    runner = Runner(
        app_name=app_name,
        agent=workflow_agent,
        session_service=session_service
    )

    user_query = "请分析一下苹果 (AAPL) 和谷歌 (GOOGL) 这两只股票，给出一个投资建议。"
    print(f"🚀 启动量化分析工作流: {user_query}")

    user_message = genai_types.Content(
        role="user",
        parts=[genai_types.Part.from_text(text=user_query)]
    )

    async for event in runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=user_message
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    print(f"📈 [Agent输出]: {part.text}")


if __name__ == "__main__":
    asyncio.run(main())