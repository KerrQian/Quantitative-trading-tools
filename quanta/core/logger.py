import logging
import sys
from typing import Optional

_default_logger = None

def get_logger(name: Optional[str] = None) -> logging.Logger:
    global _default_logger
    
    if name is None:
        if _default_logger is None:
            _default_logger = _setup_default_logger()
        return _default_logger
    
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            "[%(asctime)s] %(levelname)s - %(name)s - %(message)s"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    
    return logger

def _setup_default_logger() -> logging.Logger:
    logger = logging.getLogger("quanta")
    logger.setLevel(logging.INFO)
    
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(logging.INFO)
    
    formatter = logging.Formatter(
        "[%(asctime)s] %(levelname)s - %(name)s - %(message)s"
    )
    handler.setFormatter(formatter)
    
    logger.addHandler(handler)
    return logger
