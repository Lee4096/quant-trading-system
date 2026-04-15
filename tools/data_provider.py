# tools/data_provider.py
import os
import akshare as ak
import pandas as pd
from datetime import datetime, timedelta
import logging
from typing import Optional, Dict, Any

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AShareDataProvider:
    """A股数据提供者，支持多源容错降级"""

    def __init__(self, preferred_source: str = "akshare"):
        self.preferred = preferred_source
        self.sources = [
            ("akshare", self._fetch_from_akshare),
            ("tushare", self._fetch_from_tushare),
            ("baostock", self._fetch_from_baostock),
        ]

    def get_historical_data(
            self, symbol: str, period: str = "6mo", adjust: str = "qfq"
    ) -> Dict[str, Any]:
        """获取历史数据，自动降级"""
        period_map = {"1mo": 30, "3mo": 90, "6mo": 180, "1y": 365, "2y": 730}
        days = period_map.get(period, 180)
        start_date = (datetime.now() - timedelta(days=days)).strftime("%Y%m%d")
        end_date = datetime.now().strftime("%Y%m%d")

        for src_name, fetcher in self.sources:
            try:
                logger.info(f"尝试从 {src_name} 获取 {symbol} 历史数据")
                df = fetcher(symbol, start_date, end_date, adjust)
                if df is not None and not df.empty:
                    return self._format_result(symbol, df)
            except Exception as e:
                logger.warning(f"{src_name} 获取失败: {e}")
                continue

        return {"error": f"所有数据源均无法获取 {symbol} 历史数据"}

    def _fetch_from_akshare(self, symbol, start_date, end_date, adjust):
        df = ak.stock_zh_a_hist(
            symbol=symbol,
            period="daily",
            start_date=start_date,
            end_date=end_date,
            adjust=adjust,
        )
        if df.empty:
            raise ValueError("AkShare 返回空数据")
        return df

    def _fetch_from_tushare(self, symbol, start_date, end_date, adjust):
        # 需要设置 TUSHARE_TOKEN 环境变量
        try:
            import tushare as ts
        except ImportError:
            raise ValueError("未安装 tushare，请运行: pip install tushare")

        token = os.getenv("TUSHARE_TOKEN")
        if not token:
            raise ValueError("未配置 TUSHARE_TOKEN")
        pro = ts.pro_api(token)
        # 转换日期格式
        start = start_date[:4] + "-" + start_date[4:6] + "-" + start_date[6:]
        end = end_date[:4] + "-" + end_date[4:6] + "-" + end_date[6:]
        df = pro.daily(ts_code=symbol, start_date=start, end_date=end)
        if df.empty:
            raise ValueError("Tushare 返回空数据")
        # 字段映射为统一格式
        df = df.rename(
            columns={
                "trade_date": "日期",
                "open": "开盘",
                "high": "最高",
                "low": "最低",
                "close": "收盘",
                "vol": "成交量",
            }
        )
        df["日期"] = pd.to_datetime(df["日期"])
        return df.sort_values("日期")

    def _fetch_from_baostock(self, symbol, start_date, end_date, adjust):
        try:
            import baostock as bs
        except ImportError:
            raise ValueError("未安装 baostock，请运行: pip install baostock")

        lg = bs.login()
        if lg.error_code != "0":
            raise ValueError("Baostock 登录失败")
        # 转换代码格式（如 sh.000001）
        bs_symbol = ("sh." if symbol.startswith("6") else "sz.") + symbol
        rs = bs.query_history_k_data_plus(
            bs_symbol,
            "date,open,high,low,close,volume",
            start_date=start_date,
            end_date=end_date,
            frequency="d",
            adjustflag="2" if adjust == "qfq" else "1",
        )
        data_list = []
        while rs.next():
            data_list.append(rs.get_row_data())
        bs.logout()
        df = pd.DataFrame(data_list, columns=["日期", "开盘", "最高", "最低", "收盘", "成交量"])
        for col in ["开盘", "最高", "最低", "收盘", "成交量"]:
            df[col] = pd.to_numeric(df[col], errors="coerce")
        return df

    def _format_result(self, symbol, df):
        df = df.rename(
            columns={
                "日期": "Date",
                "开盘": "Open",
                "最高": "High",
                "最低": "Low",
                "收盘": "Close",
                "成交量": "Volume",
            }
        )
        return {
            "symbol": symbol,
            "data": df[["Date", "Open", "High", "Low", "Close", "Volume"]].to_dict(
                orient="records"
            ),
        }

    def get_current_price(self, symbol: str) -> Dict[str, Any]:
        """获取实时价格，带降级"""
        try:
            df = ak.stock_zh_a_spot_em()
            row = df[df["代码"] == symbol]
            if not row.empty:
                return {
                    "symbol": symbol,
                    "name": row.iloc[0]["名称"],
                    "price": float(row.iloc[0]["最新价"]),
                }
        except Exception as e:
            logger.warning(f"AkShare 实时价格失败: {e}")

        # 降级：尝试用腾讯接口
        try:
            df = ak.stock_zh_a_spot()
            row = df[df["代码"] == symbol]
            if not row.empty:
                return {
                    "symbol": symbol,
                    "name": row.iloc[0]["名称"],
                    "price": float(row.iloc[0]["最新价"]),
                }
        except Exception as e:
            logger.warning(f"腾讯接口失败: {e}")

        return {"error": f"无法获取 {symbol} 实时价格"}


# 全局单例
data_provider = AShareDataProvider()
