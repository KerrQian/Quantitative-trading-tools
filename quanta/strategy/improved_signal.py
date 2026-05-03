import pandas as pd
import numpy as np
from typing import TYPE_CHECKING, Dict, List, Optional
from .base import BaseStrategy
from ..data import DataProvider
from ..core import get_logger

if TYPE_CHECKING:
    from ..backtest import Executor


class MarketType:
    A_SHARE = "a_share"
    US_STOCK = "us_stock"
    CRYPTO = "crypto"


class ImprovedSignalStrategy(BaseStrategy):
    def __init__(
        self,
        provider: DataProvider,
        instruments: List[str],
        lookback: int = 20,
        position_size: int = 100,
        max_position: int = 10000,
        market_type: str = MarketType.A_SHARE
    ):
        super().__init__()
        self.provider = provider
        self.instruments = instruments
        self.lookback = lookback
        self.position_size = position_size
        self.max_position = max_position
        self.market_type = market_type
        self.logger = get_logger("ImprovedSignalStrategy")
        
        if self.market_type == MarketType.A_SHARE:
            self.allow_short = False
            self.logger.info("A股模式：已禁用做空功能")
        else:
            self.allow_short = True
            self.logger.info(f"市场模式: {market_type}，已启用做空功能")
    
    def generate_signals(self, time: pd.Timestamp, executor: "Executor") -> Dict[str, float]:
        signals = {}
        
        start_time = time - pd.Timedelta(days=self.lookback)
        df = self.provider.features(
            instruments=self.instruments,
            start_time=start_time,
            end_time=time,
            fields=["close"]
        )
        
        if len(df) == 0:
            return signals
        
        grouped = df.groupby(level=0)
        
        for inst in self.instruments:
            if inst not in grouped.groups:
                continue
            
            stock_data = grouped.get_group(inst)
            if len(stock_data) < 10:
                continue
            
            latest_price = stock_data.iloc[-1]["close"]
            mean_price = stock_data["close"].iloc[-10:].mean()
            std_price = stock_data["close"].iloc[-10:].std()
            
            if std_price <= 0.001:
                continue
            
            z_score = (latest_price - mean_price) / std_price
            
            if z_score < -1.5:
                signals[inst] = self.position_size
            elif z_score > 1.5 and self.allow_short:
                signals[inst] = -self.position_size
        
        return signals
    
    def get_market_info(self) -> Dict:
        return {
            "market_type": self.market_type,
            "allow_short": self.allow_short,
            "instruments": self.instruments
        }
