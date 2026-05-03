import requests
from typing import List, Dict, Optional, Any
import time
from .base import BaseBroker
from ..core import get_logger


class BiyingBroker(BaseBroker):
    """必盈券商数据适配器"""
    
    def __init__(self, api_key: str, base_url: str = "https://api.biyingapi.com"):
        self.api_key = api_key
        self.base_url = base_url
        self.logger = get_logger("BiyingBroker")
        self._stock_list_cache: Optional[List[Dict]] = None
        self._cache_time: Optional[float] = None
        self._cache_ttl = 3600
    
    def _make_request(self, endpoint: str, params: Optional[Dict] = None) -> Dict:
        """发起API请求"""
        url = f"{self.base_url}/{endpoint}/{self.api_key}"
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            self.logger.error(f"API请求失败: {e}")
            return {}
    
    def get_stock_list(self, force_refresh: bool = False) -> List[Dict[str, str]]:
        """获取股票列表"""
        if not force_refresh and self._stock_list_cache and self._cache_time:
            if time.time() - self._cache_time < self._cache_ttl:
                return self._stock_list_cache
        
        self.logger.info("获取股票列表...")
        data = self._make_request("hslt/list")
        
        if isinstance(data, list):
            self._stock_list_cache = data
            self._cache_time = time.time()
            self.logger.info(f"成功获取 {len(data)} 只股票")
            return data
        
        return []
    
    def get_stock_info(self, symbol: str) -> Optional[Dict]:
        """获取单只股票信息"""
        stocks = self.get_stock_list()
        for stock in stocks:
            if stock.get("dm") == symbol:
                return stock
        return None
    
    def get_realtime_quote(self, symbols: List[str]) -> Dict[str, Dict]:
        """获取实时行情（需要行情API支持）"""
        quotes = {}
        for symbol in symbols:
            stock_info = self.get_stock_info(symbol)
            if stock_info:
                quotes[symbol] = {
                    "symbol": symbol,
                    "name": stock_info.get("mc", ""),
                    "exchange": stock_info.get("jys", ""),
                    "last_price": 0.0,
                    "volume": 0,
                    "timestamp": time.time()
                }
        return quotes
    
    def get_account_info(self) -> Dict[str, Any]:
        """获取账户信息（模拟）"""
        return {
            "account_id": "DEMO_ACCOUNT",
            "cash": 100000.0,
            "total_value": 100000.0,
            "margin": 0.0,
            "message": "模拟账户 - 请配置真实券商API"
        }
    
    def get_positions(self) -> List[Dict[str, Any]]:
        """获取持仓（模拟）"""
        return []
    
    def place_order(self, symbol: str, quantity: int, price: float, order_type: str = "limit") -> Dict[str, Any]:
        """下单（模拟）"""
        order_id = f"ORD_{int(time.time() * 1000)}"
        return {
            "order_id": order_id,
            "symbol": symbol,
            "quantity": quantity,
            "price": price,
            "type": order_type,
            "status": "pending",
            "message": "模拟订单 - 请配置真实券商API"
        }
    
    def cancel_order(self, order_id: str) -> bool:
        """撤单（模拟）"""
        return True
    
    def get_orders(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """查询订单（模拟）"""
        return []
    
    def search_stocks(self, keyword: str) -> List[Dict[str, str]]:
        """搜索股票"""
        stocks = self.get_stock_list()
        keyword = keyword.upper()
        return [
            s for s in stocks
            if keyword in s.get("dm", "").upper() or keyword in s.get("mc", "").upper()
        ]
    
    def get_stocks_by_exchange(self, exchange: str) -> List[Dict[str, str]]:
        """按交易所筛选股票"""
        stocks = self.get_stock_list()
        return [s for s in stocks if s.get("jys") == exchange]
    
    def get_market_summary(self) -> Dict[str, Any]:
        """获取市场概览"""
        stocks = self.get_stock_list()
        return {
            "total_stocks": len(stocks),
            "shanghai": len([s for s in stocks if s.get("jys") == "sh"]),
            "shenzhen": len([s for s in stocks if s.get("jys") == "sz"]),
            "cache_time": self._cache_time
        }
