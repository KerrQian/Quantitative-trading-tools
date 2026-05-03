import os
from pathlib import Path
from typing import Dict, Any, Optional
from .constant import REGION_CHINA


class Config:
    def __init__(self):
        self._config: Dict[str, Any] = self._get_default()
    
    def _get_default(self) -> Dict[str, Any]:
        return {
            "data_dir": str(Path.home() / ".quanta" / "data"),
            "exp_dir": str(Path.home() / ".quanta" / "exp"),
            "region": REGION_CHINA,
            "logging_level": "INFO",
            "cache_enabled": True,
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        return self._config.get(key, default)
    
    def set(self, key: str, value: Any) -> None:
        self._config[key] = value
    
    def update(self, config: Dict[str, Any]) -> None:
        self._config.update(config)
    
    def __getitem__(self, key: str) -> Any:
        return self._config[key]
    
    def __setitem__(self, key: str, value: Any) -> None:
        self._config[key] = value
    
    def __contains__(self, key: str) -> bool:
        return key in self._config


GlobalConfig = Config()
