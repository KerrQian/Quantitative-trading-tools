import pandas as pd
import numpy as np
from typing import Optional
from .base import PredictorModel
from ..data import DataSet
from ..core import get_logger

try:
    import lightgbm as lgb
except ImportError:
    lgb = None


class LGBModel(PredictorModel):
    def __init__(self, params: Optional[dict] = None):
        super().__init__()
        
        if lgb is None:
            raise ImportError("LightGBM is not installed")
        
        self.params = params or {
            "objective": "regression",
            "metric": "mse",
            "verbosity": -1,
            "boosting_type": "gbdt",
            "learning_rate": 0.05,
            "max_depth": 6,
            "num_leaves": 64,
        }
        self.model: Optional[lgb.LGBMRegressor] = None
    
    def fit(self, dataset: DataSet):
        X_train = dataset.get_X()
        y_train = dataset.get_y()
        
        if y_train is None:
            raise ValueError("No label provided for training")
        
        self.model = lgb.LGBMRegressor(**self.params)
        self.model.fit(X_train, y_train)
        self._trained = True
    
    def predict(self, dataset: DataSet):
        if not self._trained or self.model is None:
            raise ValueError("Model not trained")
        
        X_test = dataset.get_X()
        predictions = self.model.predict(X_test)
        
        if isinstance(X_test.index, pd.MultiIndex):
            index = X_test.index
        else:
            index = X_test.index
        
        return pd.Series(predictions, index=index)
