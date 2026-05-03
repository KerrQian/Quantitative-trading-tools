# Quantitative Trading Tools

Quantitative Trading Tools (QTT) is a comprehensive quantitative trading and backtesting platform with real-time simulation capabilities, featuring AKShare integration for free financial data.

## Features

- **Free Financial Data**: Powered by AKShare, no API keys or paid subscriptions required
- **Backtesting Engine**: Comprehensive backtest system with account, exchange, execution, and reporting
- **Strategy Framework**: Extensible strategy development interface with built-in strategies
- **Real-time Simulation**: Paper trading with real-time market data simulation
- **Web Interface**: Interactive web UI for backtesting and simulation with charts
- **Multiple Strategies**: Built-in strategies including Moving Average Crossover and Buy & Hold

## Installation

```bash
cd Quantitative-trading-tools
pip install -e .
```

## Quick Start

### Web Interface

Start the web server and access the interactive UI:

```bash
python run_web.py
# Open browser at http://localhost:8080
```

### Python API

```python
import akshare as ak
from quanta.backtest import Account, Exchange, PaperTradingExecutor
from quanta.strategy import MACrossStrategy

# Use AKShare to get data
df = ak.stock_zh_a_hist(symbol="601127", period="daily",
                        start_date="20240101", end_date="20240430")

# Initialize backtest
account = Account(initial_cash=100000)
exchange = Exchange(data_provider)
executor = PaperTradingExecutor(account, exchange)

strategy = MACrossStrategy(
    provider=data_provider,
    instruments=["601127"],
    short_window=5,
    long_window=10,
    position_size=100
)

# Run backtest
for time in trading_calendar:
    signals = strategy.generate_signals(time, executor)
    for inst, qty in signals.items():
        executor.submit_order(inst, qty)
    executor.process_orders(time)
```

## License

MIT License
