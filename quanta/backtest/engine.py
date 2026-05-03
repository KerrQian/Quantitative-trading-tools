import pandas as pd
import numpy as np
from typing import Optional, Union
from tqdm import tqdm
from .account import Account
from .exchange import Exchange
from .executor import Executor, TradeOrder
from .report import Report
from ..data import DataProvider
from ..strategy import BaseStrategy
from ..core import get_logger


class BacktestEngine:
    def __init__(
        self,
        provider: DataProvider,
        strategy: BaseStrategy,
        initial_cash: float = 100000.0,
        commission: float = 0.0003,
        slippage: float = 0.0
    ):
        self.provider = provider
        self.strategy = strategy
        self.account = Account(initial_cash)
        self.exchange = Exchange(provider, commission, slippage)
        self.executor = Executor(self.account, self.exchange)
        self.logger = get_logger("BacktestEngine")
    
    def run(
        self,
        start_time: Union[pd.Timestamp, str],
        end_time: Union[pd.Timestamp, str]
    ) -> Report:
        start_time = pd.Timestamp(start_time)
        end_time = pd.Timestamp(end_time)
        
        calendar = self.provider.calendar(start_time, end_time)
        if len(calendar) == 0:
            self.logger.error("No calendar data available")
            return Report(self.account)
        
        self._initialize()
        
        for time in tqdm(calendar, desc="Backtest"):
            signals = self.strategy.generate_signals(time, self.executor)
            
            for inst, qty in signals.items():
                self.executor.send_order(inst, qty)
            
            self.executor.execute(time)
        
        report = Report(self.account)
        self.logger.info("Backtest completed")
        self.logger.info(report.summary())
        
        return report
    
    def _initialize(self):
        self.account.reset()
        self.executor.clear_orders()
