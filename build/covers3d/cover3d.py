#!/usr/bin/env python3
"""Render a 3D Reel cover: cover3d.py NAME OUT.jpg [--draft]. NAME is a file in covers/ with a function scene()."""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit3d  # noqa: E402

if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    kit3d.start()
    importlib.import_module("covers." + sys.argv[1]).scene()
    kit3d.render(sys.argv[2], "--draft" in sys.argv)
