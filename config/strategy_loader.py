# config/strategy_loader.py
import os
import yaml
from typing import Dict, Any, Optional
from pathlib import Path


class StrategyLoader:
    """加载和管理策略配置文件"""

    def __init__(self, strategies_dir: str = "strategies"):
        self.strategies_dir = Path(strategies_dir)
        self._cache: Dict[str, Dict[str, Any]] = {}

    def load_strategy(self, strategy_name: str) -> Dict[str, Any]:
        """加载指定策略的 YAML 配置"""
        if strategy_name in self._cache:
            return self._cache[strategy_name]

        file_path = self.strategies_dir / f"{strategy_name}.yaml"
        if not file_path.exists():
            raise FileNotFoundError(f"策略文件不存在: {file_path}")

        with open(file_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
        self._cache[strategy_name] = config
        return config

    def get_all_strategies(self) -> Dict[str, Dict[str, Any]]:
        """加载所有 YAML 策略文件"""
        strategies = {}
        for yaml_file in self.strategies_dir.glob("*.yaml"):
            name = yaml_file.stem
            strategies[name] = self.load_strategy(name)
        return strategies

    def get_factor_weights(self, strategy_name: str) -> Dict[str, float]:
        """获取因子权重"""
        config = self.load_strategy(strategy_name)
        return config.get("factor_weights", {})

    def get_pass_threshold(self, strategy_name: str) -> float:
        """获取筛选通过阈值"""
        config = self.load_strategy(strategy_name)
        return config.get("pass_threshold", 6.0)

    def get_risk_limits(self, strategy_name: str) -> Dict[str, float]:
        """获取风控限制"""
        config = self.load_strategy(strategy_name)
        return config.get("risk_limits", {})


# 全局单例
strategy_loader = StrategyLoader()
