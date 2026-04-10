# skills/technical_indicators/compute.py
import pandas as pd
import numpy as np
from google.adk.tools import FunctionTool


def compute_sma(prices: list, window: int = 20) -> dict:
    """计算简单移动平均"""
    series = pd.Series(prices)
    sma = series.rolling(window, min_periods=1).mean().fillna(0).tolist()
    return {"sma": sma, "window": window}


def compute_rsi(prices: list, period: int = 14) -> dict:
    """计算 RSI"""
    series = pd.Series(prices)
    delta = series.diff()
    gain = delta.clip(lower=0).rolling(period, min_periods=1).mean()
    loss = (-delta.clip(upper=0)).rolling(period, min_periods=1).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    rsi = rsi.fillna(50).tolist()
    return {"rsi": rsi, "period": period}


def compute_macd(prices: list, fast: int = 12, slow: int = 26, signal: int = 9) -> dict:
    """计算 MACD"""
    series = pd.Series(prices)
    ema_fast = series.ewm(span=fast, adjust=False).mean()
    ema_slow = series.ewm(span=slow, adjust=False).mean()
    macd_line = ema_fast - ema_slow
    signal_line = macd_line.ewm(span=signal, adjust=False).mean()
    histogram = macd_line - signal_line
    return {
        "macd": macd_line.fillna(0).tolist(),
        "signal": signal_line.fillna(0).tolist(),
        "histogram": histogram.fillna(0).tolist()
    }


def compute_bollinger(prices: list, window: int = 20, num_std: float = 2.0) -> dict:
    """计算布林带"""
    series = pd.Series(prices)
    sma = series.rolling(window, min_periods=1).mean()
    std = series.rolling(window, min_periods=1).std()
    upper = sma + num_std * std
    lower = sma - num_std * std
    return {
        "middle": sma.fillna(0).tolist(),
        "upper": upper.fillna(0).tolist(),
        "lower": lower.fillna(0).tolist()
    }


compute_sma_tool = FunctionTool(compute_sma)
compute_rsi_tool = FunctionTool(compute_rsi)
compute_macd_tool = FunctionTool(compute_macd)
compute_bollinger_tool = FunctionTool(compute_bollinger)
