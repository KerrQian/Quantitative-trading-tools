#!/usr/bin/env python3

from flask import Flask, render_template, jsonify, request
import pandas as pd
import akshare as ak
from ..data import AKShareDataProvider, RealTimeSimulator
from ..backtest import Account, Exchange, PaperTradingExecutor
from ..strategy import (
    SignalStrategy, ImprovedSignalStrategy, MACrossStrategy, 
    BuyAndHoldStrategy, MarketType, BaseStrategy
)
from ..core import get_logger


# 策略注册表
STRATEGY_REGISTRY = {
    "MACrossStrategy": {
        "display_name": "均线交叉策略",
        "class": MACrossStrategy
    },
    "BuyAndHoldStrategy": {
        "display_name": "买入并持有策略",
        "class": BuyAndHoldStrategy
    }
}


class BacktestEngine:
    """回测引擎"""
    def __init__(self):
        self.logger = get_logger("BacktestEngine")
        self.stock_names = {}
        self._load_stock_names()
    
    def _load_stock_names(self):
        """加载股票名称"""
        try:
            stock_list = ak.stock_info_a_code_name()
            for _, row in stock_list.iterrows():
                dm = row.get("code", "")
                mc = row.get("name", "")
                if dm:
                    self.stock_names[dm] = mc
            self.logger.info(f"加载了 {len(self.stock_names)} 只股票名称")
        except Exception as e:
            self.logger.warning(f"加载股票名称失败: {e}")
            self.stock_names = {
                "601127": "赛力斯",
                "000001": "平安银行",
                "000002": "万科A",
                "601318": "中国平安",
                "600519": "贵州茅台"
            }
    
    def search_stocks(self, keyword: str):
        """搜索股票"""
        results = []
        for code, name in self.stock_names.items():
            if keyword.lower() in code.lower() or keyword.lower() in name.lower():
                results.append({"code": code, "name": name})
        return results[:20]
    
    def get_strategy_list(self):
        """获取策略列表"""
        strategies = []
        for key, info in STRATEGY_REGISTRY.items():
            strategy_class = info["class"]
            config = strategy_class.get_config()
            strategies.append({
                "id": key,
                "name": info["display_name"],
                "description": config.description,
                "parameters": config.parameters
            })
        return strategies
    
    def run_backtest(self, stock_code: str, start_date: str, end_date: str,
                     strategy_id: str = "MACrossStrategy", strategy_params: dict = None,
                     initial_cash: float = 100000):
        """运行回测"""
        try:
            self.logger.info(f"开始回测 {stock_code} {start_date} 至 {end_date} 使用策略 {strategy_id}")
            
            # 获取策略类
            strategy_info = STRATEGY_REGISTRY.get(strategy_id)
            if not strategy_info:
                return {"success": False, "error": f"未知策略: {strategy_id}"}
            
            strategy_class = strategy_info["class"]
            config = strategy_class.get_config()
            
            # 验证策略参数
            if strategy_params is None:
                strategy_params = {}
            validated_params = config.validate(strategy_params)
            
            # 加载数据（需要往前多加载一些）
            start_dt = pd.Timestamp(start_date)
            end_dt = pd.Timestamp(end_date)
            data_start = (start_dt - pd.Timedelta(days=60)).strftime("%Y%m%d")
            data_end = end_dt.strftime("%Y%m%d")
            
            df = ak.stock_zh_a_hist(
                symbol=stock_code,
                period="daily",
                start_date=data_start,
                end_date=data_end,
                adjust="qfq"
            )
            
            if len(df) == 0:
                return {"success": False, "error": "没有获取到数据"}
            
            df = df.rename(columns={
                "日期": "time",
                "开盘": "open",
                "收盘": "close",
                "最高": "high",
                "最低": "low",
                "成交量": "volume"
            })
            df["time"] = pd.to_datetime(df["time"])
            df = df.set_index("time").sort_index()
            
            # 过滤回测时间
            calendar = df.index
            test_calendar = calendar[(calendar >= start_dt) & (calendar <= end_dt)]
            
            if len(test_calendar) == 0:
                return {"success": False, "error": "所选时间范围没有交易日"}
            
            # 初始化
            account = Account(initial_cash=initial_cash)
            provider = self._create_data_provider(df, stock_code)
            exchange = Exchange(provider)
            executor = PaperTradingExecutor(account, exchange)
            
            # 初始化策略
            strategy = strategy_class(
                provider=provider,
                instruments=[stock_code],
                **validated_params
            )
            
            # 执行回测
            trade_log = []
            for time in test_calendar:
                signals = strategy.generate_signals(time, executor)
                for inst, qty in signals.items():
                    executor.submit_order(inst, qty)
                executor.process_orders(time)
            
            # 生成报告
            completed_orders = executor.get_completed_orders()
            history = account.get_history()
            final_value = history["value"].iloc[-1] if not history.empty else initial_cash
            total_return = (final_value / initial_cash) - 1
            
            # 整理交易记录
            trades = []
            for order in completed_orders:
                order_dict = order.to_dict()
                order_dict["name"] = self.stock_names.get(order.instrument, order.instrument)
                trades.append(order_dict)
            
            result = {
                "success": True,
                "strategy": {
                    "id": strategy_id,
                    "name": strategy_info["display_name"],
                    "parameters": validated_params
                },
                "stock": {
                    "code": stock_code,
                    "name": self.stock_names.get(stock_code, stock_code)
                },
                "period": {
                    "start": start_date,
                    "end": end_date,
                    "days": len(test_calendar)
                },
                "parameters": {
                    "initial_cash": initial_cash
                },
                "performance": {
                    "initial_cash": initial_cash,
                    "final_value": float(final_value),
                    "total_return": float(total_return),
                    "total_trades": len(trades)
                },
                "history": {
                    "dates": [str(d.date()) for d in history.index],
                    "values": [float(v) for v in history["value"].values],
                    "returns": [float(r * 100) for r in history["return"].values]
                },
                "trades": trades
            }
            
            self.logger.info(f"回测完成，总收益 {total_return*100:.2f}%")
            return result
            
        except Exception as e:
            self.logger.error(f"回测失败: {e}")
            return {"success": False, "error": str(e)}
    
    def _create_data_provider(self, df, instrument):
        """创建简单数据提供器"""
        class SimpleDataProvider:
            def __init__(self, data_df, inst):
                self.data = data_df
                self.instrument = inst
            
            def features(self, instruments=None, start_time=None, end_time=None, fields=None):
                result = self.data.copy()
                if start_time is not None:
                    result = result[result.index >= start_time]
                if end_time is not None:
                    result = result[result.index <= end_time]
                if fields is not None:
                    available = [f for f in fields if f in result.columns]
                    result = result[available]
                return result
            
            def get_price(self, instrument, time):
                if time in self.data.index:
                    return self.data.loc[time, "close"]
                return 0.0
            
            def calendar(self, start_time=None, end_time=None, freq="day"):
                return self.data.index
            
            def get_market_summary(self):
                return {"source": "AKShare", "total_stocks": 1}
            
            def get_instrument(self):
                return self.instrument
        
        return SimpleDataProvider(df, instrument)


class BacktestSession:
    def __init__(self, data_dir: str = "data"):
        self.provider = AKShareDataProvider()
        self.realtime = RealTimeSimulator(self.provider)
        self.account = Account(initial_cash=1000000)
        self.exchange = Exchange(self.realtime)
        self.strategy = ImprovedSignalStrategy(
            self.realtime,
            ["000001.SZ", "000002.SZ", "601318.SH", "600519.SH", "600036.SH"],
            lookback=20,
            position_size=100,
            max_position=10000,
            market_type=MarketType.A_SHARE
        )
        self.executor = PaperTradingExecutor(self.account, self.exchange)
        self.logger = get_logger("BacktestSession")

        self.stock_names = {}
        self._load_stock_names()

    def _load_stock_names(self):
        """从AKShare加载股票名称"""
        try:
            stocks = self.provider.get_stock_list()
            for stock in stocks:
                dm = stock.get("dm", "")
                mc = stock.get("mc", "")
                if dm:
                    self.stock_names[dm] = mc
            self.logger.info(f"从AKShare加载了 {len(stocks)} 只股票名称")
        except Exception as e:
            self.logger.warning(f"加载股票名称失败: {e}")
            self.stock_names = {
                "000001.SZ": "平安银行",
                "000002.SZ": "万科A",
                "601318.SH": "中国平安",
                "600519.SH": "贵州茅台",
                "600036.SH": "招商银行",
            }

    def step(self):
        return self._step_simulated()

    def _step_simulated(self):
        current_time = self.realtime.get_current_time()
        if current_time is None:
            return False

        signals = self.strategy.generate_signals(current_time, self.executor)

        for inst, qty in signals.items():
            self.executor.submit_order(inst, qty)

        self.executor.process_orders(current_time)

        self.realtime.advance_time()
        return True

    def get_summary(self):
        history = self.account.get_history()
        current_time = self.realtime.get_current_time()
        prices = self.exchange.get_all_prices(current_time) if current_time else {}
        total_value = self.account.current.value(prices)

        if history.empty:
            return {
                "cash": 1000000.0,
                "value": 1000000.0,
                "return": 0.0,
                "trades": 0,
                "positions_value": 0.0,
                "long_value": 0.0,
                "short_value": 0.0
            }

        return {
            "cash": float(self.account.current.cash),
            "value": float(total_value),
            "return": float((total_value / self.account.initial_cash) - 1.0),
            "trades": len(self.executor.get_completed_orders()),
            "positions_value": float(total_value - self.account.current.cash),
            "long_value": float(sum(q * prices.get(inst, 0) for inst, q in self.account.current.long_positions.items())),
            "short_value": float(sum(q * prices.get(inst, 0) for inst, q in self.account.current.short_positions.items()))
        }

    def get_history(self):
        history = self.account.get_history()
        if history.empty:
            return {"dates": [], "values": [], "returns": []}

        return {
            "dates": [str(d) for d in history.index],
            "values": [float(v) for v in history["value"].values],
            "returns": [float(r) * 100 for r in history["return"].values]
        }

    def get_positions(self):
        positions = self.executor.get_all_positions()
        result = []
        for inst, qty in positions["long"].items():
            name = self.stock_names.get(inst.replace(".SZ", "").replace(".SH", ""), inst)
            result.append({
                "instrument": inst,
                "name": name,
                "quantity": float(qty),
                "type": "long"
            })
        for inst, qty in positions["short"].items():
            name = self.stock_names.get(inst.replace(".SZ", "").replace(".SH", ""), inst)
            result.append({
                "instrument": inst,
                "name": name,
                "quantity": float(qty),
                "type": "short"
            })
        return result

    def get_orders(self):
        completed = self.executor.get_completed_orders()
        orders = []
        for o in completed:
            order_dict = o.to_dict()
            name = self.stock_names.get(o.instrument.replace(".SZ", "").replace(".SH", ""), o.instrument)
            order_dict["name"] = name
            orders.append(order_dict)
        return orders

    def get_strategy_info(self):
        market_names = {
            MarketType.A_SHARE: "沪深A股",
            MarketType.US_STOCK: "美股",
            MarketType.CRYPTO: "加密货币"
        }
        return {
            "name": "均值回归策略 (Z-Score)",
            "description": f"{market_names.get(self.strategy.market_type, '未知')}均值回归策略",
            "instruments": self.strategy.instruments,
            "parameters": {
                "lookback": self.strategy.lookback,
                "position_size": self.strategy.position_size,
                "max_position": self.strategy.max_position
            },
            "market_info": {
                "market_type": self.strategy.market_type,
                "allow_short": self.strategy.allow_short,
                "market_name": market_names.get(self.strategy.market_type, "未知")
            }
        }

    def get_broker_info(self):
        summary = self.provider.get_market_summary()
        return {
            "connected": True,
            "broker": "AKShare",
            "source": summary.get("source", "AKShare"),
            "total_stocks": summary.get("total_stocks", 0),
            "data_type": "免费开源"
        }

    def search_stocks(self, keyword: str):
        """搜索股票"""
        return self.provider.search_stocks(keyword)

    def reset(self):
        self.realtime.reset()
        self.account.reset()
        self.executor.reset()


def create_app():
    app = Flask(__name__, template_folder="templates")
    session = BacktestSession()
    backtest_engine = BacktestEngine()

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/api/summary")
    def api_summary():
        return jsonify(session.get_summary())

    @app.route("/api/history")
    def api_history():
        return jsonify(session.get_history())

    @app.route("/api/positions")
    def api_positions():
        return jsonify(session.get_positions())

    @app.route("/api/orders")
    def api_orders():
        return jsonify(session.get_orders())

    @app.route("/api/strategy")
    def api_strategy():
        return jsonify(session.get_strategy_info())

    @app.route("/api/broker")
    def api_broker():
        return jsonify(session.get_broker_info())

    @app.route("/api/broker/search", methods=["GET"])
    def api_broker_search():
        keyword = request.args.get("keyword", "")
        stocks = session.search_stocks(keyword)
        return jsonify(stocks)

    @app.route("/api/step", methods=["POST"])
    def api_step():
        count = request.json.get("count", 1)
        for _ in range(count):
            if not session.step():
                break
        return jsonify({"success": True})

    @app.route("/api/reset", methods=["POST"])
    def api_reset():
        session.reset()
        return jsonify({"success": True})

    @app.route("/api/run", methods=["POST"])
    def api_run():
        while session.step():
            pass
        return jsonify({"success": True})
    
    # ========== 回测API ==========
    @app.route("/api/backtest/search", methods=["GET"])
    def api_backtest_search():
        keyword = request.args.get("keyword", "")
        stocks = backtest_engine.search_stocks(keyword)
        return jsonify(stocks)
    
    @app.route("/api/backtest/strategies", methods=["GET"])
    def api_backtest_strategies():
        """获取策略列表"""
        strategies = backtest_engine.get_strategy_list()
        return jsonify({"success": True, "strategies": strategies})
    
    @app.route("/api/backtest/run", methods=["POST"])
    def api_backtest_run():
        try:
            data = request.json
            stock_code = data.get("stock_code", "601127")
            start_date = data.get("start_date", "2024-04-01")
            end_date = data.get("end_date", "2024-04-30")
            strategy_id = data.get("strategy_id", "MACrossStrategy")
            strategy_params = data.get("strategy_params", {})
            initial_cash = data.get("initial_cash", 100000)
            
            result = backtest_engine.run_backtest(
                stock_code=stock_code,
                start_date=start_date,
                end_date=end_date,
                strategy_id=strategy_id,
                strategy_params=strategy_params,
                initial_cash=initial_cash
            )
            return jsonify(result)
        except Exception as e:
            return jsonify({"success": False, "error": str(e)})

    return app


if __name__ == "__main__":
    app = create_app()
    # 避免在 debug 模式下的双重执行问题
    app.run(host="0.0.0.0", port=8080, debug=False)
