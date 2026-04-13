"""
Cross-process DEM download lock for concurrent Ortho4XP runs.

Problem: O4_DEM_Utils.ensure_elevation() downloads Viewfinder ZIPs that contain
multiple (lat,lon) DEM files. Two parallel processes can:
  1. Both see os.path.exists(target) == False (TOCTOU)
  2. Both download the same ZIP
  3. Both extract and overwrite the same .hgt files while readers in another
     process read partial data.

Fix: serialize ensure_elevation() across processes via fcntl.flock on a
single lockfile. Download is rare after warmup, so coarse locking is fine.

Usage: import this module once before calling any Ortho4XP step.
  import dem_lock_patch  # side-effect: wraps ensure_elevation
"""
import fcntl
import functools
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
import O4_DEM_Utils

_LOCK_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "Elevation_data",
    ".ensure_elevation.lock",
)
_orig_ensure_elevation = O4_DEM_Utils.ensure_elevation


@functools.wraps(_orig_ensure_elevation)
def ensure_elevation_locked(source, lat, lon, verbose=True):
    os.makedirs(os.path.dirname(_LOCK_PATH), exist_ok=True)
    with open(_LOCK_PATH, "w") as lockf:
        fcntl.flock(lockf.fileno(), fcntl.LOCK_EX)
        try:
            return _orig_ensure_elevation(source, lat, lon, verbose)
        finally:
            fcntl.flock(lockf.fileno(), fcntl.LOCK_UN)


O4_DEM_Utils.ensure_elevation = ensure_elevation_locked
