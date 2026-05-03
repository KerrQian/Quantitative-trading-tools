import pandas as pd
import numpy as np
from typing import TYPE_CHECKING, Dict, List
from .base import BaseStrategy, StrategyConfig
from ..data import DataProvider
from ..core import get_logger

if TYPE_CHECKING:
    from ..backtest import Executor


class MACrossStrategy(BaseStrategy):
    """均线交叉策略 - 短期均线上穿长期均线买入，下穿卖出"""
    
    @classmethod
    def get_config(cls) -> StrategyConfig:
        """获取策略配置"""
        config = super().get_config()
        config.add_param(
            "short_window", "int", 5, 
            "短期均线周期", min_value=1, max_value=20
        ).add_param(
            "long_window", "int", 10, 
            "长期均线周期", min_value=5, max_value=100
        ).add_param(
            "position_size", "int", 100, 
            "每次交易股数", min_value=1, max_value=10000
        ).add_param(
            "max_position", "int", 10000, 
            "最大持仓股数", min_value=100, max_value=100000
        )
        return config
    
    def __init__(
        self,
        provider: DataProvider,
        instruments: List[str],
        short_window: int = 5,
        long_window: int = 10,
        position_size: int = 100,
        max_position: int = 10000
    ):
        super().__init__()
        self.provider = provider
        self.instruments = instruments
        self.short_window = short_window
        self.long_window = long_window
        self.position_size = position_size
        self.max_position = max_position
        self.logger = get_logger("MACrossStrategy")
        self.last_signal = {}
    
    def generate_signals(self, time: pd.Timestamp, executor: "Executor") -> Dict[str, float]:
        signals = {}
        
        for inst in self.instruments:
            # 获取历史数据
            days_needed = self.long_window + 5
            start_time = time - pd.Timedelta(days=days_needed)
            df = self.provider.features(
                instruments=[inst],
                start_time=start_time,
                end_time=time,
                fields=["close"]
            )
            
            if len(df) == 0:
                continue
            
            stock_data = df
            if isinstance(df.index, pd.MultiIndex):
                stock_data = df.loc[inst]
            
            if len(stock_data) < self.long_window:
                continue
            
            # 计算均线
            close = stock_data["close"]
            short_ma = close.rolling(window=self.short_window).mean().iloc[-1]
            long_ma = close.rolling(window=self.long_window).mean().iloc[-1]
            prev_short_ma = close.rolling(window=self.short_window).mean().iloc[-2] if len(close) > self.short_window else short_ma
            prev_long_ma = close.rolling(window=self.long_window).mean().iloc[-2] if len(close) > self.long_window else long_ma
            
            # 金叉买入，死叉卖出
            signal = 0
            if prev_short_ma <= prev_long_ma and short_ma > long_ma:
                # 金叉，买入
                current_pos = executor.get_all_positions()["long"].get(inst, 0)
                if current_pos < self.max_position:
                    signal = self.position_size
            elif prev_short_ma >= prev_long_ma and short_ma < long_ma:
                # 死叉，卖出
                current_pos = executor.get_all_positions()["long"].get(inst, 0)
                if current_pos > 0:
                    signal = -current_pos
            
            if signal != 0:
                signals[inst] = signal
                self.last_signal[inst] = signal
        
        return signals
