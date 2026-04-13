# main.py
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
        name="HybridQuantWorkflow",
        sub_agents=[
            create_research_agent(),
            create_security_selection_agent(),
            create_portfolio_strategy_agent(),
            create_risk_monitoring_agent(),
            create_trade_execution_agent()
        ],
        description="声明式 Skill + 执行式 FunctionTool 融合的量化投资流水线"
    )


async def main():
    workflow_agent = create_trading_workflow()
    session_service = InMemorySessionService()
    app_name = "HybridQuantApp"
    user_id = "quant_user"
    session_id = "hybrid_session"

    # 正确的会话创建方式：使用关键字参数
    try:
        session = await session_service.create_session(
            app_name=app_name,
            user_id=user_id,
            session_id=session_id,
            state={}
        )
        print(f"✅ 会话 '{session.id}' 创建成功")
    except Exception as e:
        # 如果会话已存在，则尝试获取
        print(f"⚠️ 会话创建失败（可能已存在）: {e}")
        session = await session_service.get_session(
            app_name=app_name,
            user_id=user_id,
            session_id=session_id
        )
        if session:
            print(f"✅ 使用已存在的会话 '{session.id}'")
        else:
            print("❌ 无法获取或创建会话，退出")
            return

    runner = Runner(
        app_name=app_name,
        agent=workflow_agent,
        session_service=session_service
    )

    user_query = "请分析平安银行 (000001)、贵州茅台 (600519) 和五粮液 (000858) 这三只股票，并给出一个最优投资组合建议。"
    print(f"🚀 启动融合工作流: {user_query}")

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
                    print(f"📈 [Agent]: {part.text}")


if __name__ == "__main__":
    asyncio.run(main())
