# skills/risk_metrics/calculate.py
import numpy as np
import pandas as pd
from google.adk.tools import FunctionTool


def calculate_var(returns: list, confidence: float = 0.95) -> dict:
    """历史模拟法计算 Value at Risk (百分比形式)"""
    if not returns:
        return {"error": "收益列表为空"}
    var = np.percentile(returns, (1 - confidence) * 100)
    return {"var": round(abs(var), 6), "confidence": confidence}


def calculate_max_drawdown(portfolio_values: list) -> dict:
    """计算最大回撤百分比"""
    series = pd.Series(portfolio_values)
    rolling_max = series.expanding().max()
    drawdown = (series - rolling_max) / rolling_max
    max_dd = drawdown.min()
    return {"max_drawdown": round(max_dd, 6), "drawdown_series": drawdown.fillna(0).tolist()}


def calculate_sharpe(returns: list, risk_free_rate: float = 0.02) -> dict:
    """计算年化夏普比率"""
    if len(returns) < 2:
        return {"error": "数据不足"}
    mean_ret = np.mean(returns)
    std_ret = np.std(returns)
    if std_ret == 0:
        sharpe = 0
    else:
        sharpe = (mean_ret * 252 - risk_free_rate) / (std_ret * np.sqrt(252))
    return {"sharpe_ratio": round(sharpe, 4), "annualized": True}


calculate_var_tool = FunctionTool(calculate_var)
calculate_max_drawdown_tool = FunctionTool(calculate_max_drawdown)
calculate_sharpe_tool = FunctionTool(calculate_sharpe)
