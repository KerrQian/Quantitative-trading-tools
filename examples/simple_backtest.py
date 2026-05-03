#!/usr/bin/env python3
"""Simple backtest example with dummy data"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
import numpy as np
from datetime import datetime, timedelta


def generate_sample_data(data_dir: str = "data"):
    """Generate dummy data for testing"""
    data_path = Path(data_dir)
    data_path.mkdir(exist_ok=True)
    
    dates = pd.date_range(start="2020-01-01", end="2023-12-31", freq="B")
    
    calendar_data = pd.DataFrame({
        "date": dates
    })
    calendar_data.to_csv(data_path / "calendar_day.csv", index=False)
    
    instruments = ["AAPL", "GOOGL", "MSFT", "TSLA"]
    
    all_data = []
    np.random.seed(42)
    
    for inst in instruments:
        close_prices = 100.0 * np.exp(np.random.randn(len(dates)).cumsum() * 0.02)
        high_prices = close_prices * (1 + np.random.rand(len(dates)) * 0.02)
        low_prices = close_prices * (1 - np.random.rand(len(dates)) * 0.02)
        open_prices = low_prices + np.random.rand(len(dates)) * (high_prices - low_prices)
        
        for i, date in enumerate(dates):
            all_data.append({
                "instrument": inst,
                "time": date,
                "close": close_prices[i],
                "high": high_prices[i],
                "low": low_prices[i],
                "open": open_prices[i],
            })
    
    df = pd.DataFrame(all_data)
    df = df.set_index(["instrument", "time"])
    df.to_parquet(data_path / "features.parquet")
    
    return data_path


def main():
    print("Generating sample data...")
    data_dir = generate_sample_data()
    print(f"Sample data generated to {data_dir}")
    
    import quanta
    from quanta.data import FileProvider
    from quanta.strategy import SignalStrategy
    from quanta.backtest import BacktestEngine
    
    print("Initializing quanta...")
    provider = FileProvider(str(data_dir))
    instruments = ["AAPL", "GOOGL", "MSFT", "TSLA"]
    
    strategy = SignalStrategy(provider, instruments, lookback=20)
    
    print("Starting backtest...")
    engine = BacktestEngine(
        provider=provider,
        strategy=strategy,
        initial_cash=100000.0,
        commission=0.0003,
        slippage=0.001
    )
    
    report = engine.run("2020-01-01", "2023-12-31")
    print("\n" + "=" * 50)
    print("Backtest Results:")
    print(report.summary())
    print("=" * 50)


if __name__ == "__main__":
    main()
