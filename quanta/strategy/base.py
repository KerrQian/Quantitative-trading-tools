import abc
import pandas as pd
from typing import TYPE_CHECKING, Dict, List, Optional, Any
from ..core import get_logger

if TYPE_CHECKING:
    from ..backtest import Executor


class StrategyConfig:
    """策略配置"""
    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        self.parameters: Dict[str, Dict[str, Any]] = {}
    
    def add_param(self, name: str, type: str, default: Any, 
                  description: str = "", min_value: Any = None, 
                  max_value: Any = None, options: List[Any] = None):
        """添加参数"""
        self.parameters[name] = {
            "type": type,
            "default": default,
            "description": description,
            "min": min_value,
            "max": max_value,
            "options": options
        }
        return self
    
    def validate(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """验证和转换参数"""
        result = {}
        for name, config in self.parameters.items():
            value = params.get(name, config["default"])
            # 类型转换
            if config["type"] == "int":
                value = int(value)
            elif config["type"] == "float":
                value = float(value)
            elif config["type"] == "bool":
                value = bool(value)
            # 范围检查
            if config["min"] is not None and value < config["min"]:
                raise ValueError(f"参数 {name} 不能小于 {config['min']}")
            if config["max"] is not None and value > config["max"]:
                raise ValueError(f"参数 {name} 不能大于 {config['max']}")
            result[name] = value
        return result


class BaseStrategy(abc.ABC):
    def __init__(self, name: Optional[str] = None):
        self.name = name or self.__class__.__name__
        self.logger = get_logger(self.name)
    
    @classmethod
    def get_config(cls) -> StrategyConfig:
        """获取策略配置"""
        config = StrategyConfig(cls.__name__, cls.__doc__ or "")
        return config
    
    @abc.abstractmethod
    def generate_signals(self, time: pd.Timestamp, executor: "Executor") -> Dict[str, float]:
        pass
    
    def reset(self):
        pass
