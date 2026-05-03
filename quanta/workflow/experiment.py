import time
from typing import Callable, Optional
from .recorder import Recorder
from ..core import get_logger


class Experiment:
    def __init__(
        self,
        name: str,
        description: Optional[str] = None,
        save_path: Optional[str] = None
    ):
        self.name = name
        self.description = description
        self.save_path = save_path
        self.logger = get_logger("Experiment")
        self.recorder = Recorder(name)
    
    def run(self, func: Callable, **kwargs) -> dict:
        self.logger.info(f"Starting experiment: {self.name}")
        
        start_time = time.time()
        
        try:
            result = func(self.recorder, **kwargs)
            
            elapsed_time = time.time() - start_time
            self.recorder.log_metric("elapsed_time", elapsed_time)
            
            if self.save_path:
                self.recorder.save(self.save_path)
            
            self.logger.info(f"Experiment {self.name} completed in {elapsed_time:.2f}s")
            
            return result
        
        except Exception as e:
            self.logger.error(f"Experiment {self.name} failed: {e}")
            raise
