import pandas as pd
from typing import TYPE_CHECKING, Dict, List
from .base import BaseStrategy, StrategyConfig
from ..data import DataProvider
from ..core import get_logger

if TYPE_CHECKING:
    from ..backtest import Executor


class BuyAndHoldStrategy(BaseStrategy):
    """买入并持有策略 - 第一天买入并持有到结束"""
    
    @classmethod
    def get_config(cls) -> StrategyConfig:
        """获取策略配置"""
        config = super().get_config()
        config.add_param(
            "position_size", "int", 1000, 
            "买入数量", min_value=100, max_value=100000
        )
        return config
    
    def __init__(
        self,
        provider: DataProvider,
        instruments: List[str],
        position_size: int = 1000
    ):
        super().__init__()
        self.provider = provider
        self.instruments = instruments
        self.position_size = position_size
        self.logger = get_logger("BuyAndHoldStrategy")
        self.has_bought = {}
    
    def generate_signals(self, time: pd.Timestamp, executor: "Executor") -> Dict[str, float]:
        signals = {}
        
        for inst in self.instruments:
            if inst not in self.has_bought:
                self.has_bought[inst] = False
            
            if not self.has_bought[inst]:
                # 还没买入，第一天买入
                signals[inst] = self.position_size
                self.has_bought[inst] = True
                self.logger.info(f"{time}: 买入 {inst} {self.position_size} 股")
        
        return signals
    
    def reset(self):
        self.has_bought = {}
