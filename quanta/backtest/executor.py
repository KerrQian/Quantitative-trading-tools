import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Union
from .account import Account
from .exchange import Exchange
from ..core import get_logger


class TradeOrder:
    def __init__(self, instrument: str, quantity: float):
        self.instrument = instrument
        self.quantity = quantity
    
    def __repr__(self):
        return f"TradeOrder({self.instrument}, {self.quantity})"


class Executor:
    def __init__(
        self,
        account: Account,
        exchange: Exchange,
    ):
        self.account = account
        self.exchange = exchange
        self.logger = get_logger("Executor")
        self.orders: List[TradeOrder] = []
    
    def send_order(self, instrument: str, quantity: float) -> None:
        self.orders.append(TradeOrder(instrument, quantity))
    
    def clear_orders(self) -> None:
        self.orders = []
    
    def execute(self, time: pd.Timestamp) -> None:
        for order in self.orders:
            price, commission = self.exchange.execute(order.instrument, order.quantity, time)
            if price > 0:
                self.account.trade(order.instrument, order.quantity, price)
        
        prices = self.exchange.get_all_prices(time)
        self.account.update(time, prices)
        
        self.clear_orders()
    
    def get_position(self) -> Dict[str, float]:
        return self.account.current.holdings
    
    def get_orders(self) -> List[TradeOrder]:
        return self.orders
