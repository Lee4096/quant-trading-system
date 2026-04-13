# tools/portfolio_optimizer.py
import numpy as np
import pandas as pd
from google.adk.tools import FunctionTool


def optimize_mean_variance(returns_dict: dict) -> dict:
    """简化版均值-方差优化（随机权重演示，实际可用PyPortfolioOpt）"""
    returns_df = pd.DataFrame(returns_dict)
    mean_returns = returns_df.mean()
    cov_matrix = returns_df.cov()
    num = len(returns_df.columns)
    weights = np.random.random(num)
    weights /= weights.sum()
    port_ret = np.dot(weights, mean_returns)
    port_vol = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
    return {
        "weights": {ticker: round(w, 4) for ticker, w in zip(returns_df.columns, weights)},
        "expected_daily_return": round(port_ret, 6),
        "expected_volatility": round(port_vol, 6),
        "sharpe_ratio": round(port_ret / port_vol, 4) if port_vol > 0 else 0,
        "note": "基于随机权重的简化优化，生产环境请替换为PyPortfolioOpt"
    }


optimize_mean_variance_tool = FunctionTool(optimize_mean_variance)
