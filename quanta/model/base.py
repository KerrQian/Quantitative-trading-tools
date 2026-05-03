import abc
import pickle
from pathlib import Path
from typing import Any, Optional
from ..data import DataSet
from ..core import get_logger


class BaseModel(abc.ABC):
    def __init__(self):
        self.logger = get_logger(self.__class__.__name__)
        self._trained = False
    
    @abc.abstractmethod
    def fit(self, dataset: DataSet):
        pass
    
    @abc.abstractmethod
    def predict(self, dataset: DataSet) -> Any:
        pass
    
    @property
    def is_trained(self) -> bool:
        return self._trained
    
    def save(self, path: str):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "wb") as f:
            pickle.dump(self, f)
    
    @classmethod
    def load(cls, path: str) -> "BaseModel":
        with open(path, "rb") as f:
            return pickle.load(f)


class PredictorModel(BaseModel):
    @abc.abstractmethod
    def predict(self, dataset: DataSet) -> Any:
        pass
