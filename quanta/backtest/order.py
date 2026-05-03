import pandas as pd
from enum import Enum
from typing import Optional, Dict


class OrderStatus(Enum):
    PENDING = "pending"
    FILLED = "filled"
    PARTIAL = "partial"
    CANCELLED = "cancelled"
    REJECTED = "rejected"


class Order:
    def __init__(
        self,
        instrument: str,
        quantity: float,
        price: float = 0.0,
        order_id: Optional[str] = None
    ):
        self.order_id = order_id or f"ORD_{pd.Timestamp.now().value}"
        self.instrument = instrument
        self.quantity = quantity
        self.price = price
        self.filled_quantity = 0.0
        self.status = OrderStatus.PENDING
        self.create_time = pd.Timestamp.now()
        self.fill_time: Optional[pd.Timestamp] = None
    
    def fill(self, quantity: float, price: float):
        self.filled_quantity += quantity
        self.price = price
        if abs(self.filled_quantity) >= abs(self.quantity):
            self.status = OrderStatus.FILLED
            self.fill_time = pd.Timestamp.now()
        else:
            self.status = OrderStatus.PARTIAL
    
    def cancel(self):
        if self.status == OrderStatus.PENDING:
            self.status = OrderStatus.CANCELLED
    
    def to_dict(self) -> Dict:
        return {
            "order_id": self.order_id,
            "instrument": self.instrument,
            "quantity": self.quantity,
            "price": self.price,
            "filled_quantity": self.filled_quantity,
            "status": self.status.value,
            "create_time": str(self.create_time),
            "fill_time": str(self.fill_time) if self.fill_time else None
        }
    
    def __repr__(self) -> str:
        return f"Order({self.order_id}, {self.instrument}, {self.quantity}, {self.status.value})"
