"""Backward-compatible re-export of the database layer.

The real implementation lives in `utils.db`. This shim keeps legacy
scripts (seed_*.py, rebuild_database.py) importing unchanged.
"""
from utils.db import *  # noqa: F401,F403
