# agents/backtest_agent.py
from google.adk.agents import Agent
from tools.backtest import PredictionBacktester


def create_backtest_agent():
    """创建回测验证 Agent"""
    return Agent(
        name="BacktestAgent",
        model="deepseek/deepseek-chat",
        instruction="""
你是回测验证专家。你的职责是评估历史预测的准确性。

工作流程：
1. 加载指定日期的预测数据
2. 获取实际行情数据进行对比
3. 计算预测准确率、收益率等指标
4. 生成回测报告

输出应包含：
- 预测准确率统计
- 各股票预测与实际表现对比
- 改进建议
        """,
        tools=[],
        description="验证历史预测准确性并生成回测报告"
    )
