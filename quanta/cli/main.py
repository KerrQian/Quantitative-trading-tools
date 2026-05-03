#!/usr/bin/env python3

import argparse
import sys
from typing import Optional
from ..data import FileProvider
from ..strategy import SignalStrategy
from ..backtest import BacktestEngine
from ..core import get_logger


def run_backtest(
    data_dir: str = "data",
    instruments: Optional[str] = None,
    start_time: str = "2020-01-01",
    end_time: str = "2023-12-31",
    initial_cash: float = 100000.0,
    commission: float = 0.0003,
    slippage: float = 0.0,
    lookback: int = 20,
):
    logger = get_logger("CLI")
    
    inst_list = instruments.split(",") if instruments else ["AAPL", "GOOGL", "MSFT", "TSLA"]
    
    logger.info(f"Starting backtest with instruments: {inst_list}")
    logger.info(f"Time range: {start_time} to {end_time}")
    logger.info(f"Initial cash: ${initial_cash:,.2f}")
    logger.info(f"Commission rate: {commission*100:.2f}%")
    logger.info(f"Slippage rate: {slippage*100:.2f}%")
    
    provider = FileProvider(data_dir)
    strategy = SignalStrategy(provider, inst_list, lookback=lookback)
    
    engine = BacktestEngine(
        provider=provider,
        strategy=strategy,
        initial_cash=initial_cash,
        commission=commission,
        slippage=slippage
    )
    
    report = engine.run(start_time, end_time)
    
    print("\n" + "=" * 60)
    print(report.summary())
    print("=" * 60)
    
    return report


def main():
    parser = argparse.ArgumentParser(
        prog="quanta",
        description="Quanta - Quantitative Investment Platform CLI",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    backtest_parser = subparsers.add_parser(
        "backtest",
        help="Run backtest with specified parameters",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    
    backtest_parser.add_argument(
        "-d", "--data-dir",
        type=str,
        default="data",
        help="Path to data directory"
    )
    
    backtest_parser.add_argument(
        "-i", "--instruments",
        type=str,
        default="AAPL,GOOGL,MSFT,TSLA",
        help="Comma-separated list of instruments"
    )
    
    backtest_parser.add_argument(
        "-s", "--start-time",
        type=str,
        default="2020-01-01",
        help="Start time (YYYY-MM-DD)"
    )
    
    backtest_parser.add_argument(
        "-e", "--end-time",
        type=str,
        default="2023-12-31",
        help="End time (YYYY-MM-DD)"
    )
    
    backtest_parser.add_argument(
        "-c", "--initial-cash",
        type=float,
        default=100000.0,
        help="Initial cash amount"
    )
    
    backtest_parser.add_argument(
        "--commission",
        type=float,
        default=0.0003,
        help="Commission rate per trade"
    )
    
    backtest_parser.add_argument(
        "--slippage",
        type=float,
        default=0.001,
        help="Slippage rate"
    )
    
    backtest_parser.add_argument(
        "--lookback",
        type=int,
        default=20,
        help="Lookback period for signal strategy"
    )
    
    args = parser.parse_args()
    
    if args.command == "backtest":
        run_backtest(
            data_dir=args.data_dir,
            instruments=args.instruments,
            start_time=args.start_time,
            end_time=args.end_time,
            initial_cash=args.initial_cash,
            commission=args.commission,
            slippage=args.slippage,
            lookback=args.lookback
        )
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
