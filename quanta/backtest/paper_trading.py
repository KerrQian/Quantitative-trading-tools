import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from .account import Account
from .exchange import Exchange
from .order import Order, OrderStatus
from ..data import DataProvider
from ..core import get_logger


class PaperTradingExecutor:
    def __init__(
        self,
        account: Account,
        exchange: Exchange
    ):
        self.account = account
        self.exchange = exchange
        self.logger = get_logger("PaperTrading")
        self.pending_orders: List[Order] = []
        self.completed_orders: List[Order] = []
    
    def submit_order(self, instrument: str, quantity: float) -> Order:
        order = Order(instrument=instrument, quantity=quantity)
        self.pending_orders.append(order)
        self.logger.info(f"Submitted order: {order}")
        return order
    
    def cancel_order(self, order_id: str) -> bool:
        for order in self.pending_orders:
            if order.order_id == order_id:
                order.cancel()
                self.pending_orders.remove(order)
                self.completed_orders.append(order)
                self.logger.info(f"Cancelled order: {order}")
                return True
        return False
    
    def process_orders(self, current_time: pd.Timestamp) -> List[Order]:
        filled_orders = []
        
        for order in self.pending_orders[:]:
            price = self.exchange.get_price(order.instrument, current_time)
            
            if price > 0:
                slippage = price * self.exchange.slippage
                if order.quantity > 0:
                    fill_price = price + slippage
                else:
                    fill_price = price - slippage
                
                self.account.trade(order.instrument, order.quantity, fill_price)
                order.fill(order.quantity, fill_price)
                
                filled_orders.append(order)
                self.pending_orders.remove(order)
                self.completed_orders.append(order)
                
                self.logger.info(f"Filled order: {order} at {fill_price}")
            else:
                self.logger.warning(f"Cannot fill order {order.order_id}, no price available")
        
        prices = self.exchange.get_all_prices(current_time)
        self.account.update(current_time, prices)
        
        return filled_orders
    
    def get_pending_orders(self) -> List[Order]:
        return self.pending_orders
    
    def get_completed_orders(self) -> List[Order]:
        return self.completed_orders
    
    def get_long_positions(self) -> Dict[str, float]:
        return dict(self.account.current.long_positions)
    
    def get_short_positions(self) -> Dict[str, float]:
        return dict(self.account.current.short_positions)
    
    def get_all_positions(self) -> Dict[str, Dict[str, float]]:
        return {
            "long": self.get_long_positions(),
            "short": self.get_short_positions()
        }
    
    def get_account_value(self) -> float:
        return self.account.current.value(self.exchange.get_all_prices(pd.Timestamp.now()))
    
    def reset(self):
        self.account.reset()
        self.pending_orders = []
        self.completed_orders = []
