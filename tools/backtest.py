# tools/backtest.py
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import pandas as pd
from tools.data_provider import data_provider


class PredictionBacktester:
    """预测回测验证器"""

    def __init__(self, predictions_dir: str = "predictions"):
        self.predictions_dir = predictions_dir
        os.makedirs(predictions_dir, exist_ok=True)

    def save_prediction(self, symbol: str, prediction_data: Dict[str, Any]) -> None:
        """保存当日预测结果"""
        date_str = datetime.now().strftime("%Y%m%d")
        filename = f"{date_str}_{symbol}.json"
        path = os.path.join(self.predictions_dir, filename)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(prediction_data, f, ensure_ascii=False, indent=2)

    def load_prediction(self, date_str: str, symbol: str) -> Optional[Dict[str, Any]]:
        """加载指定日期的预测"""
        filename = f"{date_str}_{symbol}.json"
        path = os.path.join(self.predictions_dir, filename)
        if not os.path.exists(path):
            return None
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def evaluate_prediction(
            self, date_str: str, symbol: str
    ) -> Optional[Dict[str, Any]]:
        """评估单日预测的准确性"""
        pred = self.load_prediction(date_str, symbol)
        if not pred:
            return None

        # 获取预测日和次日的行情
        pred_date = datetime.strptime(date_str, "%Y%m%d")
        next_date = (pred_date + timedelta(days=1)).strftime("%Y%m%d")

        hist = data_provider.get_historical_data(symbol, period="5d")
        if "error" in hist:
            return {"error": "无法获取行情数据"}

        df = pd.DataFrame(hist["data"])
        df["Date"] = pd.to_datetime(df["Date"])

        pred_day_data = df[df["Date"] == pred_date]
        next_day_data = df[df["Date"] == next_date]

        if pred_day_data.empty or next_day_data.empty:
            return {"error": "数据不足"}

        pred_close = pred_day_data.iloc[0]["Close"]
        next_close = next_day_data.iloc[0]["Close"]
        actual_return = (next_close - pred_close) / pred_close

        predicted_score = pred.get("confidence_score", 5)
        predicted_direction = "bullish" if predicted_score >= 6 else "bearish"
        actual_direction = "bullish" if actual_return > 0 else "bearish"
        correct = predicted_direction == actual_direction

        return {
            "symbol": symbol,
            "pred_date": date_str,
            "predicted_direction": predicted_direction,
            "actual_direction": actual_direction,
            "actual_return_pct": round(actual_return * 100, 2),
            "correct": correct,
        }

    def batch_evaluate(self, date_str: str) -> pd.DataFrame:
        """批量评估指定日期的所有预测"""
        results = []
        for file in os.listdir(self.predictions_dir):
            if file.startswith(date_str) and file.endswith(".json"):
                symbol = file.replace(f"{date_str}_", "").replace(".json", "")
                eval_result = self.evaluate_prediction(date_str, symbol)
                if eval_result and "error" not in eval_result:
                    results.append(eval_result)

        if not results:
            return pd.DataFrame()

        df = pd.DataFrame(results)
        accuracy = df["correct"].mean()
        print(f"\n===== 回测报告 ({date_str}) =====")
        print(f"总预测数: {len(df)}")
        print(f"准确率: {accuracy:.2%}")
        print(df.to_string(index=False))
        return df


# 命令行入口
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="回测验证工具")
    parser.add_argument("--date", type=str, default=None, help="回测日期 YYYYMMDD")
    args = parser.parse_args()

    backtester = PredictionBacktester()
    if args.date:
        backtester.batch_evaluate(args.date)
    else:
        yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y%m%d")
        backtester.batch_evaluate(yesterday)
