# skills/portfolio_optimizer/optimize.py
import numpy as np
import pandas as pd
from google.adk.tools import FunctionTool


def optimize_mean_variance(returns_dict: dict, target_return: float = None) -> dict:
    """
    简化版均值-方差优化。
    输入：{"AAPL": [0.01, -0.005, ...], "GOOGL": [...]}
    返回最优权重。
    注：此处用随机权重演示，实际可集成 PyPortfolioOpt。
    """
    returns_df = pd.DataFrame(returns_dict)
    mean_returns = returns_df.mean()
    cov_matrix = returns_df.cov()
    num_assets = len(returns_df.columns)

    # 简单随机权重模拟（真实场景应使用优化器）
    weights = np.random.random(num_assets)
    weights /= weights.sum()

    port_return = np.dot(weights, mean_returns)
    port_vol = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))

    result = {
        "weights": {ticker: round(w, 4) for ticker, w in zip(returns_df.columns, weights)},
        "expected_daily_return": round(port_return, 6),
        "expected_volatility": round(port_vol, 6),
        "sharpe_ratio": round(port_return / port_vol, 4) if port_vol > 0 else 0,
        "note": "基于随机权重的简化优化，生产环境请替换为 PyPortfolioOpt"
    }
    return result


def optimize_risk_parity(returns_dict: dict) -> dict:
    """风险平价简化版，返回等风险贡献权重（模拟）"""
    returns_df = pd.DataFrame(returns_dict)
    num_assets = len(returns_df.columns)
    # 简化：根据波动率倒数分配权重
    vols = returns_df.std()
    inv_vols = 1 / vols
    weights = inv_vols / inv_vols.sum()
    result = {
        "weights": {ticker: round(w, 4) for ticker, w in zip(returns_df.columns, weights)},
        "method": "inverse_volatility",
        "note": "简化版风险平价，实际可使用 hierarchical risk parity"
    }
    return result


optimize_mean_variance_tool = FunctionTool(optimize_mean_variance)
optimize_risk_parity_tool = FunctionTool(optimize_risk_parity)
