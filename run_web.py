#!/usr/bin/env python3
"""Quanta Web 启动脚本"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))

from quanta.web.app import create_app

app = create_app()
app.run(host="0.0.0.0", port=8080, debug=False)
