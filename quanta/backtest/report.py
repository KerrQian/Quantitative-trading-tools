import pandas as pd
import numpy as np
from typing import Dict, Any
from .account import Account
from ..core import get_logger


class Report:
    def __init__(self, account: Account):
        self.account = account
        self.logger = get_logger("Report")
    
    def calculate_metrics(self) -> Dict[str, Any]:
        df = self.account.get_history()
        if df.empty:
            return {}
        
        returns = df["value"].pct_change().dropna()
        
        total_return = df["value"].iloc[-1] / self.account.initial_cash - 1
        if len(returns) == 0:
            annual_return = total_return
        else:
            days = (df.index[-1] - df.index[0]).days
            annual_return = (1 + total_return) ** (365 / days) - 1
        
        if len(returns) > 0:
            vol = returns.std()
            sharpe = returns.mean() / (vol + 1e-8) * np.sqrt(252)
        else:
            vol = 0
            sharpe = 0
        
        max_dd = self._max_drawdown(df["value"])
        
        return {
            "total_return": total_return,
            "annual_return": annual_return,
            "volatility": vol,
            "sharpe_ratio": sharpe,
            "max_drawdown": max_dd,
            "trades": len(self.account.get_trades()),
        }
    
    def _max_drawdown(self, series: pd.Series) -> float:
        cummax = series.cummax()
        dd = series / cummax - 1
        return dd.min()
    
    def summary(self) -> str:
        metrics = self.calculate_metrics()
        df = self.account.get_history()
        
        output = []
        output.append("=== Backtest Report ===")
        output.append(f"Initial Cash: {self.account.initial_cash}")
        
        if not df.empty:
            output.append(f"Final Value: {df['value'].iloc[-1]:.2f}")
        output.append(f"Total Return: {metrics.get('total_return') * 100:.2f}%")
        output.append(f"Annual Return: {metrics.get('annual_return') * 100:.2f}%")
        output.append(f"Sharpe Ratio: {metrics.get('sharpe_ratio'):.2f}")
        output.append(f"Max Drawdown: {metrics.get('max_drawdown') * 100:.2f}%")
        output.append(f"Number of Trades: {metrics.get('trades')}")
        
        return "\n".join(output)
    
    def to_dict(self) -> Dict[str, Any]:
        return self.calculate_metrics()
