#!/usr/bin/env python3
"""赛力斯股票回测 - 2024年4月1日-4月30日"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
import numpy as np
import akshare as ak
from quanta.backtest import Account, Exchange, PaperTradingExecutor


class SimpleStrategy:
    """简单的均线交叉策略"""

    def __init__(self, short_window=5, long_window=10):
        self.short_window = short_window
        self.long_window = long_window
        self.prices = []

    def generate_signal(self, price):
        """生成交易信号"""
        self.prices.append(price)

        if len(self.prices) < self.long_window:
            return 0

        short_ma = np.mean(self.prices[-self.short_window:])
        long_ma = np.mean(self.prices[-self.long_window:])

        if short_ma > long_ma:
            return 100
        elif short_ma < long_ma:
            return -100
        return 0


class DataProvider:
    """简单的AKShare数据提供器"""

    def __init__(self):
        self.data = {}
        self._load_data()

    def _load_data(self):
        """加载赛力斯数据"""
        print("📊 正在从AKShare获取赛力斯(601127)数据...")

        df = ak.stock_zh_a_hist(
            symbol="601127",
            period="daily",
            start_date="20240301",
            end_date="20240430",
            adjust="qfq"
        )

        df = df.rename(columns={
            "日期": "time",
            "开盘": "open",
            "收盘": "close",
            "最高": "high",
            "最低": "low",
            "成交量": "volume"
        })
        df["time"] = pd.to_datetime(df["time"])
        df = df.set_index("time")

        self.data = df
        print(f"✅ 成功加载 {len(df)} 个交易日数据 (3月+4月用于计算均线)")

    def calendar(self, start_time=None, end_time=None, freq="day"):
        """获取交易日历"""
        if self.data.empty:
            return pd.DatetimeIndex([])
        return self.data.index

    def features(self, instruments=None, start_time=None, end_time=None, fields=None):
        """获取特征数据"""
        df = self.data.copy()

        if start_time is not None:
            start_time = pd.Timestamp(start_time)
            df = df[df.index >= start_time]

        if end_time is not None:
            end_time = pd.Timestamp(end_time)
            df = df[df.index <= end_time]

        if fields is not None:
            available_fields = [f for f in fields if f in df.columns]
            df = df[available_fields]

        return df

    def get_price(self, instrument, time):
        """获取指定时间的价格"""
        if time in self.data.index:
            return self.data.loc[time, "close"]
        return 0.0


class BacktestEngine:
    """回测引擎"""

    def __init__(self):
        self.provider = DataProvider()
        self.account = Account(initial_cash=100000)
        self.exchange = Exchange(self.provider)
        self.executor = PaperTradingExecutor(self.account, self.exchange)
        self.strategy = SimpleStrategy(short_window=5, long_window=10)
        self.trade_log = []

    def run(self):
        """运行回测"""
        print("\n" + "="*70)
        print("🚀 开始回测 - 赛力斯(601127) 2024年4月")
        print("="*70)

        calendar = self.provider.calendar()
        april_data = calendar[calendar >= "2024-04-01"]

        print(f"\n回测期间: 2024-04-01 至 2024-04-30")
        print(f"交易日数: {len(april_data)} 天")
        print(f"策略: 均线交叉策略 (MA5 & MA10)")

        for time in april_data:
            price = self.provider.get_price("601127", time)

            if price <= 0:
                continue

            signal = self.strategy.generate_signal(price)

            if signal > 0:
                print(f"\n[{time.strftime('%Y-%m-%d')}] 📈 买入信号 @ ¥{price:.2f}")
                self.executor.submit_order("601127", 100)
                order_price = price * 1.001
                self.account.trade("601127", 100, order_price)
                self.trade_log.append({
                    "date": time,
                    "action": "BUY",
                    "price": price,
                    "quantity": 100
                })
                print(f"  → 买入 100 股 @ ¥{order_price:.2f}")

            elif signal < 0:
                current_pos = self.account.current.long_positions.get("601127", 0)
                if current_pos > 0:
                    print(f"\n[{time.strftime('%Y-%m-%d')}] 📉 卖出信号 @ ¥{price:.2f}")
                    self.executor.submit_order("601127", -100)
                    order_price = price * 0.999
                    self.account.trade("601127", -100, order_price)
                    self.trade_log.append({
                        "date": time,
                        "action": "SELL",
                        "price": price,
                        "quantity": 100
                    })
                    print(f"  → 卖出 100 股 @ ¥{order_price:.2f}")

            self.executor.process_orders(time)

        return self.generate_report()

    def generate_report(self):
        """生成回测报告"""
        print("\n" + "="*70)
        print("📊 回测报告")
        print("="*70)

        if not self.trade_log:
            print("⚠️ 没有交易记录")
            return

        print(f"\n【账户信息】")
        print(f"  初始资金: ¥{self.account.initial_cash:,.2f}")

        positions = self.account.current.long_positions.get("601127", 0)
        last_price = self.provider.get_price("601127", self.provider.calendar()[-1])

        if positions > 0:
            final_value = self.account.current.cash + positions * last_price
        else:
            final_value = self.account.current.cash

        print(f"  最终价值: ¥{final_value:,.2f}")
        print(f"  总收益: {((final_value / self.account.initial_cash) - 1) * 100:.2f}%")
        print(f"  持仓现金: ¥{self.account.current.cash:,.2f}")
        print(f"  持仓数量: {positions} 股")

        print(f"\n【交易统计】")
        print(f"  总交易次数: {len(self.trade_log)}")

        buy_count = sum(1 for t in self.trade_log if t['action'] == 'BUY')
        sell_count = sum(1 for t in self.trade_log if t['action'] == 'SELL')
        print(f"  买入次数: {buy_count}")
        print(f"  卖出次数: {sell_count}")

        print(f"\n【交易明细】")
        for i, trade in enumerate(self.trade_log, 1):
            print(f"  {i}. {trade['date'].strftime('%Y-%m-%d')} | {trade['action']:4s} | "
                  f"¥{trade['price']:.2f} x {trade['quantity']}")

        return self.trade_log


def main():
    print("="*70)
    print("赛力斯(601127)股票回测")
    print("回测期间: 2024年4月1日 - 2024年4月30日")
    print("策略: 均线交叉策略 (MA5 上穿/下穿 MA10)")
    print("="*70)

    engine = BacktestEngine()
    report = engine.run()

    print("\n" + "="*70)
    print("✅ 回测完成!")
    print("="*70)


if __name__ == "__main__":
    main()
