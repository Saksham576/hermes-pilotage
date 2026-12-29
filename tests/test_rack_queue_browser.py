"""The overview rack keeps the queue count readable at desktop and phone widths."""
import os
import shutil
import subprocess
from pathlib import Path

import pytest


def test_rack_queue_browser():
    if not shutil.which('node') or not os.environ.get('REACT_ESM_DIR'):
        pytest.skip('set REACT_ESM_DIR and PW_MODULE to run the rendered check')
    subprocess.run(['node', str(Path(__file__).with_name('rack_queue_browser.cjs'))], check=True, timeout=180)
