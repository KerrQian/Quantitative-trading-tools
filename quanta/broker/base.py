from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Any
import pandas as pd


class BaseBroker(ABC):
    """券商适配器基类"""
    
    @abstractmethod
    def get_stock_list(self) -> List[Dict[str, str]]:
        """获取股票列表"""
        pass
    
    @abstractmethod
    def get_realtime_quote(self, symbols: List[str]) -> Dict[str, Dict]:
        """获取实时行情"""
        pass
    
    @abstractmethod
    def get_account_info(self) -> Dict[str, Any]:
        """获取账户信息"""
        pass
    
    @abstractmethod
    def get_positions(self) -> List[Dict[str, Any]]:
        """获取持仓"""
        pass
    
    @abstractmethod
    def place_order(self, symbol: str, quantity: int, price: float, order_type: str = "limit") -> Dict[str, Any]:
        """下单"""
        pass
    
    @abstractmethod
    def cancel_order(self, order_id: str) -> bool:
        """撤单"""
        pass
    
    @abstractmethod
    def get_orders(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """查询订单"""
        pass
