#!/usr/bin/env python
from setuptools import setup, find_packages

setup(
    name="quantitative-trading-tools",
    version="0.1.0",
    description="Quantitative Trading and Backtesting Platform",
    author="",
    packages=find_packages(),
    install_requires=[
        "pandas>=1.0",
        "numpy>=1.19",
        "tqdm>=4.50",
        "pyarrow>=10.0",
        "flask>=2.0",
        "akshare>=1.0",
    ],
    extras_require={
        "lightgbm": ["lightgbm>=3.0"],
    },
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "quantitative-trading-tools=quanta.cli.main:main",
        ],
    },
)
