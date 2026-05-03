#!/usr/bin/env python3
"""Generate A-share (沪深A股) sample data"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
import numpy as np
from datetime import datetime, timedelta


def generate_ashare_data(data_dir: str = "data"):
    """Generate dummy A-share data for testing"""
    data_path = Path(data_dir)
    data_path.mkdir(exist_ok=True)
    
    dates = pd.date_range(start="2020-01-01", end="2023-12-31", freq="B")
    
    calendar_data = pd.DataFrame({"date": dates})
    calendar_data.to_csv(data_path / "calendar_day.csv", index=False)
    
    instruments = ["000001.SZ", "000002.SZ", "601318.SH", "600519.SH", "600036.SH"]
    names = {
        "000001.SZ": "平安银行",
        "000002.SZ": "万科A",
        "601318.SH": "中国平安",
        "600519.SH": "贵州茅台",
        "600036.SH": "招商银行"
    }
    
    all_data = []
    np.random.seed(42)
    
    for inst in instruments:
        base_price = {
            "000001.SZ": 12.0,
            "000002.SZ": 25.0,
            "601318.SH": 50.0,
            "600519.SH": 1000.0,
            "600036.SH": 35.0
        }[inst]
        
        drift = np.random.randn(len(dates)) * 0.02 + 0.0002
        close_prices = base_price * np.exp(drift.cumsum())
        high_prices = close_prices * (1 + np.random.rand(len(dates)) * 0.03)
        low_prices = close_prices * (1 - np.random.rand(len(dates)) * 0.03)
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
    
    print(f"Generated A-share data for {len(instruments)} stocks")
    print(f"Date range: {dates[0]} to {dates[-1]}")
    print(f"Total trading days: {len(dates)}")
    print(f"Instruments:")
    for inst in instruments:
        print(f"  {inst} - {names[inst]}")
    
    return data_path


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Generate A-share sample data")
    parser.add_argument("--data-dir", type=str, default="data", help="Data directory")
    args = parser.parse_args()
    
    generate_ashare_data(args.data_dir)
