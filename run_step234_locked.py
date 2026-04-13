#!/usr/bin/env python3
"""Wrapper: apply DEM lock patch, then delegate to run_step234."""
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
import dem_lock_patch  # noqa: F401 — side-effect wraps ensure_elevation
runpy.run_path(os.path.join(HERE, "run_step234.py"), run_name="__main__")
