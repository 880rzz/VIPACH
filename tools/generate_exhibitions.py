#!/usr/bin/env python3
"""Retired club archive: keep the historical launcher as a redirects-only entry point."""
from pathlib import Path
import runpy

if __name__ == '__main__':
    runpy.run_path(str(Path(__file__).with_name('legacy_redirects.py')), run_name='__main__')
