# skills/backtest_engine/backtest.py
import pandas as pd
import numpy as np
from google.adk.tools import FunctionTool


def run_backtest(prices: list, signals: list, initial_capital: float = 100000) -> dict:
    """
    简单的向量化回测。
    signals: 1 表示全仓买入，-1 表示全仓卖出/做空，0 表示持有。
    返回回测绩效指标。
    """
    if len(prices) != len(signals):
        return {"error": "价格和信号长度不一致"}

    df = pd.DataFrame({"price": prices, "signal": signals})
    df["position"] = df["signal"].replace(0, pd.NA).fillna(method="ffill").fillna(0)
    df["daily_return"] = df["price"].pct_change() * df["position"].shift(1)
    df["cum_return"] = (1 + df["daily_return"]).cumprod()
    df["portfolio_value"] = initial_capital * df["cum_return"]

    total_return = (df["portfolio_value"].iloc[-1] / initial_capital - 1) * 100
    daily_returns = df["daily_return"].dropna().tolist()
    if daily_returns:
        sharpe = np.mean(daily_returns) / np.std(daily_returns) * np.sqrt(252) if np.std(daily_returns) != 0 else 0
    else:
        sharpe = 0

    # 计算最大回撤
    rolling_max = df["portfolio_value"].expanding().max()
    drawdown = (df["portfolio_value"] - rolling_max) / rolling_max
    max_dd = drawdown.min() * 100

    return {
        "initial_capital": initial_capital,
        "final_value": round(df["portfolio_value"].iloc[-1], 2),
        "total_return_percent": round(total_return, 2),
        "annual_sharpe": round(sharpe, 2),
        "max_drawdown_percent": round(max_dd, 2)
    }


run_backtest_tool = FunctionTool(run_backtest)
