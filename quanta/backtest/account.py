import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from ..core import get_logger


class Position:
    def __init__(self):
        self.cash: float = 0.0
        self.long_positions: Dict[str, float] = {}
        self.short_positions: Dict[str, float] = {}
    
    def value(self, prices: Dict[str, float]) -> float:
        total = self.cash
        for inst, qty in self.long_positions.items():
            total += qty * prices.get(inst, 0.0)
        for inst, qty in self.short_positions.items():
            total -= qty * prices.get(inst, 0.0)
        return total
    
    def __repr__(self) -> str:
        return f"Position(cash={self.cash}, long={self.long_positions}, short={self.short_positions})"


class Account:
    def __init__(self, initial_cash: float = 100000.0):
        self.initial_cash = initial_cash
        self.cash = initial_cash
        self.current = Position()
        self.current.cash = initial_cash
        self.history: List[pd.Series] = []
        self.trades: List[Dict] = []
        self.logger = get_logger("Account")
    
    def trade(self, instrument: str, quantity: float, price: float) -> None:
        cost = quantity * price
        
        if quantity > 0:
            total_cost = cost + self._calculate_commission(cost)
            if total_cost > self.current.cash:
                self.logger.warning(f"Insufficient cash for trade {instrument}: need {total_cost}, have {self.current.cash}")
                return
            self.current.cash -= total_cost
            self.current.long_positions[instrument] = self.current.long_positions.get(instrument, 0.0) + quantity
        elif quantity < 0:
            qty = abs(quantity)
            proceeds = qty * price
            commission = self._calculate_commission(proceeds)
            self.current.cash += proceeds - commission
            self.current.short_positions[instrument] = self.current.short_positions.get(instrument, 0.0) + qty
        
        self.trades.append({
            "instrument": instrument,
            "quantity": quantity,
            "price": price,
            "type": "buy" if quantity > 0 else "sell_short" if quantity < 0 else "unknown",
            "cash_after": self.current.cash
        })
    
    def _calculate_commission(self, amount: float) -> float:
        return amount * 0.0003
    
    def close_short(self, instrument: str, quantity: float, price: float) -> None:
        cost = quantity * price + self._calculate_commission(quantity * price)
        if cost > self.current.cash:
            self.logger.warning(f"Insufficient cash to close short {instrument}")
            return
        self.current.cash -= cost
        self.current.short_positions[instrument] -= quantity
        if self.current.short_positions[instrument] <= 0:
            del self.current.short_positions[instrument]
        
        self.trades.append({
            "instrument": instrument,
            "quantity": -quantity,
            "price": price,
            "type": "cover_short",
            "cash_after": self.current.cash
        })
    
    def update(self, time: pd.Timestamp, prices: Dict[str, float]) -> None:
        time = pd.Timestamp(time)
        total_value = self.current.value(prices)
        self.history.append(pd.Series({
            "time": time,
            "cash": float(self.current.cash),
            "value": float(total_value),
            "return": float((total_value / self.initial_cash) - 1.0)
        }, name=time))
        self.cash = self.current.cash
    
    def get_history(self) -> pd.DataFrame:
        if not self.history:
            return pd.DataFrame()
        df = pd.concat(self.history, axis=1).T
        df["time"] = pd.to_datetime(df["time"])
        df = df.set_index("time")
        df = df.astype({"cash": float, "value": float, "return": float})
        return df
    
    def get_trades(self) -> pd.DataFrame:
        if not self.trades:
            return pd.DataFrame()
        return pd.DataFrame(self.trades)
    
    def get_positions_summary(self) -> Dict:
        return {
            "cash": self.current.cash,
            "long": dict(self.current.long_positions),
            "short": dict(self.current.short_positions)
        }
    
    def reset(self) -> None:
        self.cash = self.initial_cash
        self.current = Position()
        self.current.cash = self.initial_cash
        self.history = []
        self.trades = []
