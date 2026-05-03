import pandas as pd
import numpy as np
from typing import TYPE_CHECKING, Dict, List, Optional
from .base import BaseStrategy
from ..data import DataProvider
from ..core import get_logger

if TYPE_CHECKING:
    from ..backtest import Executor


class SignalStrategy(BaseStrategy):
    def __init__(
        self,
        provider: DataProvider,
        instruments: List[str],
        lookback: int = 20
    ):
        super().__init__()
        self.provider = provider
        self.instruments = instruments
        self.lookback = lookback
        self.logger = get_logger("SignalStrategy")
    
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
        
        latest_prices = df.groupby(level=0).last()
        earlier_prices = df.groupby(level=0).first()
        
        for inst in latest_prices.index:
            if inst not in earlier_prices.index:
                continue
            
            change = (latest_prices.loc[inst, "close"] - earlier_prices.loc[inst, "close"]) / earlier_prices.loc[inst, "close"]
            
            if change > 0.05:
                signals[inst] = 10
            elif change < -0.05:
                signals[inst] = -10
        
        return signals
