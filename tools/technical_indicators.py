# tools/technical_indicators.py
import pandas as pd
import numpy as np
from google.adk.tools import FunctionTool


def compute_sma(prices: list, window: int = 20) -> dict:
    series = pd.Series(prices)
    sma = series.rolling(window, min_periods=1).mean().fillna(0).tolist()
    return {"sma": sma, "window": window}


def compute_rsi(prices: list, period: int = 14) -> dict:
    series = pd.Series(prices)
    delta = series.diff()
    gain = delta.clip(lower=0).rolling(period, min_periods=1).mean()
    loss = (-delta.clip(upper=0)).rolling(period, min_periods=1).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    rsi = rsi.fillna(50).tolist()
    return {"rsi": rsi, "period": period}


compute_sma_tool = FunctionTool(compute_sma)
compute_rsi_tool = FunctionTool(compute_rsi)
