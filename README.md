# Quantitative Trading Tools

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License">
  <img src="https://img.shields.io/badge/AKShare-1.0+-orange.svg" alt="AKShare">
</p>

**Quantitative Trading Tools (QTT)** 是一款功能完善的量化交易与回测平台，具备实时模拟交易能力，集成了 AKShare 免费金融数据源。

## 🎯 核心特性

- **🌐 免费数据源**: 基于 AKShare，无 API Key，无需付费订阅
- **📊 强大回测引擎**: 完整的账户、交易所、执行器风控系统
- **📈 策略框架**: 可扩展的策略开发接口，支持自定义策略
- **⚡ 实时模拟**: 支持实时市场数据模拟的纸盘交易
- **🖥️ Web 界面**: 交互式 Web UI，集成 ECharts 可视化
- **🔧 策略配置**: 灵活的策略参数配置系统

## 🏗️ 系统架构

```
Quantitative Trading Tools
├── quanta/                    # 核心包
│   ├── backtest/             # 回测引擎
│   │   ├── account.py        # 账户管理
│   │   ├── exchange.py       # 交易所
│   │   ├── executor.py       # 订单执行
│   │   ├── order.py          # 订单模型
│   │   ├── paper_trading.py  # 纸盘交易
│   │   └── report.py         # 报告生成
│   ├── strategy/             # 策略模块
│   │   ├── base.py          # 策略基类
│   │   ├── ma_cross.py      # 均线交叉策略
│   │   └── buy_and_hold.py  # 买入持有策略
│   ├── broker/              # 券商接口
│   ├── data/                # 数据提供器
│   ├── web/                 # Web 应用
│   │   ├── app.py           # Flask 应用
│   │   └── templates/       # HTML 模板
│   └── ...
├── examples/                 # 示例代码
└── tests/                   # 测试用例
```

## 📦 安装

### 环境要求

- Python 3.8+
- pip

### 安装步骤

```bash
# 克隆项目
git clone https://github.com/KerrQian/Quantitative-trading-tools.git
cd Quantitative-trading-tools

# 安装依赖
pip install -e .
```

### 依赖项

- pandas >= 1.0
- numpy >= 1.19
- akshare >= 1.0
- flask >= 2.0
- pyarrow >= 10.0

## 🚀 快速开始

### Web 界面（推荐）

启动 Web 服务器并访问交互式界面：

```bash
python run_web.py
```

然后在浏览器中打开 http://localhost:8080

**功能特点：**
- 📈 实时模拟交易
- 🔍 股票搜索
- ⚙️ 策略回测
- 📊 可视化图表
- 📝 交易记录

### Python API

```python
import akshare as ak
import pandas as pd
from quanta.backtest import Account, Exchange, PaperTradingExecutor
from quanta.strategy import MACrossStrategy

# 1. 准备数据
df = ak.stock_zh_a_hist(
    symbol="601127",
    period="daily",
    start_date="20240101",
    end_date="20240430",
    adjust="qfq"
)

# 2. 数据预处理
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

# 3. 初始化回测组件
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

# 4. 执行回测
trading_calendar = df.index
for time in trading_calendar:
    signals = strategy.generate_signals(time, executor)
    for inst, qty in signals.items():
        executor.submit_order(inst, qty)
    executor.process_orders(time)

# 5. 获取结果
report = account.get_history()
print(report)
```

## 📈 内置策略

### 1. 均线交叉策略 (MACrossStrategy)

短期均线上穿长期均线时买入，下穿时卖出。

**参数：**
- `short_window`: 短期均线周期（默认 5）
- `long_window`: 长期均线周期（默认 10）
- `position_size`: 每次交易股数（默认 100）
- `max_position`: 最大持仓股数（默认 10000）

### 2. 买入并持有策略 (BuyAndHoldStrategy)

在回测开始时买入，目标持仓。

**参数：**
- `position_size`: 买入数量（默认 1000）

## 🎨 Web 界面使用指南

### 模拟交易 Tab

1. 查看当前账户状态（现金、持仓、市值）
2. 查看实时净值曲线和收益率曲线
3. 查看持仓明细和交易记录
4. 一键步进或全速运行

### 策略回测 Tab

1. **选择股票**: 搜索并选择要回测的股票
2. **设置时间**: 选择回测的开始和结束日期
3. **选择策略**: 从下拉菜单选择策略
4. **配置参数**: 根据选择的策略调整参数
5. **开始回测**: 点击按钮执行回测
6. **查看结果**: 查看性能指标、净值曲线、交易记录

## 🔧 自定义策略开发

```python
from quanta.strategy.base import BaseStrategy, StrategyConfig
from typing import Dict, List

class MyCustomStrategy(BaseStrategy):
    """自定义策略"""
    
    @classmethod
    def get_config(cls) -> StrategyConfig:
        config = super().get_config()
        config.add_param(
            "param1", "int", 10,
            "参数1描述", min_value=1, max_value=100
        )
        return config
    
    def __init__(self, provider, instruments, param1=10):
        super().__init__()
        self.provider = provider
        self.instruments = instruments
        self.param1 = param1
    
    def generate_signals(self, time, executor) -> Dict[str, float]:
        signals = {}
        # 实现你的策略逻辑
        return signals
```

## 📊 回测指标说明

- **初始资金**: 回测开始时的现金
- **最终资金**: 回测结束时的总资产
- **总收益率**: (最终资金 - 初始资金) / 初始资金 × 100%
- **交易次数**: 成功执行的买卖订单总数

## 🛠️ 项目结构

```
Quantitative-trading-tools/
├── .gitignore              # Git 忽略规则
├── README.md               # 项目文档
├── setup.py                # 安装配置
├── run_web.py              # Web 服务器入口
├── quanta/                 # 核心包
│   ├── __init__.py
│   ├── backtest/           # 回测引擎
│   ├── broker/              # 券商接口
│   ├── cli/                 # 命令行工具
│   ├── core/                # 核心模块
│   ├── data/                # 数据提供器
│   ├── model/               # 模型库
│   ├── strategy/            # 策略实现
│   ├── utils/               # 工具函数
│   ├── web/                 # Web 应用
│   └── workflow/            # 工作流
├── examples/               # 示例代码
└── tests/                  # 测试用例
```

## 📝 示例代码

查看 `examples/` 目录获取更多示例：

- `backtest_sailesi.py` - 赛力斯股票回测示例
- `compare_strategies.py` - 策略对比示例
- `simple_backtest.py` - 简单回测示例

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 👤 作者

KerrQian

## 🔗 相关链接

- GitHub: https://github.com/KerrQian/Quantitative-trading-tools
- AKShare: https://github.com/akfamily/akshare
- 文档: [待补充]

---

⭐ 如果这个项目对您有帮助，请给我们一个 Star！
