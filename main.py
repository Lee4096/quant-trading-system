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
        description="基于 ADK + Skills 的模块化量化投资流水线"
    )


async def main():
    workflow_agent = create_trading_workflow()
    session_service = InMemorySessionService()
    app_name = "QuantTradingApp"
    user_id = "quant_user"
    session_id = "trading_session"

    # 显式创建 Session，确保成功
    try:
        await session_service.create_session(
            app_name=app_name,
            user_id=user_id,
            session_id=session_id,
        )
        print(f"✅ 会话 '{session_id}' 创建成功")
    except Exception as e:
        print(f"⚠️ 会话创建异常: {e}")
        # 如果是因为已存在，则先删除再创建，或直接使用现有会话
        try:
            # 尝试获取已存在的会话
            session = await session_service.get_session(
                app_name=app_name,
                user_id=user_id,
                session_id=session_id,
            )
            if session is None:
                # 如果不存在，重新创建
                await session_service.create_session(
                    app_name=app_name,
                    user_id=user_id,
                    session_id=session_id,
                )
                print(f"✅ 重新创建会话 '{session_id}' 成功")
            else:
                print(f"✅ 使用已存在的会话 '{session_id}'")
        except Exception as e2:
            print(f"❌ 无法创建或获取会话: {e2}")
            return

    # 二次确认会话存在
    session = await session_service.get_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id,
    )
    if session is None:
        print("❌ 会话创建失败，退出")
        return

    runner = Runner(
        app_name=app_name,
        agent=workflow_agent,
        session_service=session_service
    )

    user_query = "请分析平安银行 (000001)、贵州茅台 (600519) 和五粮液 (000858) 这三只股票，并给出一个最优投资组合建议。"
    print(f"🚀 启动量化工作流: {user_query}")

    user_message = genai_types.Content(
        role="user",
        parts=[genai_types.Part.from_text(text=user_query)]
    )

    try:
        async for event in runner.run_async(
                user_id=user_id,
                session_id=session_id,
                new_message=user_message
        ):
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        print(f"📈 [Agent输出]: {part.text}")
    except Exception as e:
        print(f"❌ 运行工作流时出错: {e}")


if __name__ == "__main__":
    asyncio.run(main())
