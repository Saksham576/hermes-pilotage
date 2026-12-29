"""Responsive pace tiles in a real browser, including loading and empty data."""
import os
import shutil
import subprocess
from pathlib import Path

import pytest


def test_pace_layout_browser():
    if not shutil.which('node') or not os.environ.get('REACT_ESM_DIR') or not (os.environ.get('PW_MODULE') or os.environ.get('NODE_PATH')):
        pytest.skip('set REACT_ESM_DIR and NODE_PATH or PW_MODULE to run the browser check')
    subprocess.run(['node', str(Path(__file__).with_name('pace_layout_browser.cjs'))], check=True, timeout=120)
