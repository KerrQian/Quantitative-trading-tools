import pickle
from pathlib import Path
from typing import Any, Dict, Optional
from ..core import get_logger


class Recorder:
    def __init__(self, name: Optional[str] = None):
        self.name = name or "default"
        self.logger = get_logger("Recorder")
        self._objects: Dict[str, Any] = {}
        self._metrics: Dict[str, Any] = {}
    
    def log_object(self, name: str, obj: Any):
        self._objects[name] = obj
    
    def log_metric(self, name: str, value: Any):
        self._metrics[name] = value
    
    def get_object(self, name: str) -> Any:
        return self._objects.get(name)
    
    def get_metric(self, name: str) -> Any:
        return self._metrics.get(name)
    
    def save(self, path: str):
        data = {
            "objects": self._objects,
            "metrics": self._metrics,
        }
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "wb") as f:
            pickle.dump(data, f)
        self.logger.info(f"Recorder saved to {path}")
    
    @classmethod
    def load(cls, path: str) -> "Recorder":
        with open(path, "rb") as f:
            data = pickle.load(f)
        
        recorder = cls()
        recorder._objects = data.get("objects", {})
        recorder._metrics = data.get("metrics", {})
        return recorder
