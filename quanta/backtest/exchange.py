import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Union
from ..data import DataProvider
from ..core import get_logger


class Exchange:
    def __init__(
        self,
        provider: DataProvider,
        commission: float = 0.0003,
        slippage: float = 0.0
    ):
        self.provider = provider
        self.commission = commission
        self.slippage = slippage
        self.logger = get_logger("Exchange")
        self._price_cache = {}
    
    def get_price(self, instrument: str, time: Union[pd.Timestamp, np.datetime64]) -> float:
        time = pd.Timestamp(time)
        cache_key = (instrument, str(time.date()))
        if cache_key in self._price_cache:
            return self._price_cache[cache_key]
        
        df = self.provider.features(
            instruments=[instrument],
            start_time=time - pd.Timedelta("1day"),
            end_time=time,
            fields=["close"]
        )
        if len(df) > 0:
            price = df.iloc[-1]["close"]
            self._price_cache[cache_key] = price
            return price
        return 0.0
    
    def get_prices(self, instruments: List[str], time: pd.Timestamp) -> Dict[str, float]:
        result = {}
        for inst in instruments:
            result[inst] = self.get_price(inst, time)
        return result
    
    def execute(self, instrument: str, quantity: float, time: Union[pd.Timestamp, np.datetime64]) -> tuple:
        price = self.get_price(instrument, time)
        if price <= 0:
            return 0.0, 0.0
        
        slippage = price * self.slippage
        if quantity > 0:
            price += slippage
        else:
            price -= slippage
        
        commission = abs(quantity) * price * self.commission
        return price, commission
    
    def get_all_prices(self, time: Union[pd.Timestamp, np.datetime64]) -> Dict[str, float]:
        time = pd.Timestamp(time)
        df = self.provider.features(
            start_time=time - pd.Timedelta("1day"),
            end_time=time,
            fields=["close"]
        )
        if len(df) == 0:
            return {}

        prices = {}
        instrument = "unknown"
        if hasattr(self.provider, 'get_instrument'):
            instrument = self.provider.get_instrument()
        
        for t, row in df.iterrows():
            if t == time:
                prices[instrument] = row["close"]
                break
        return prices

