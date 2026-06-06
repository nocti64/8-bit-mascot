import subprocess
import sys
from pathlib import Path


def pytest_configure(config):
    if not Path("assets/tim/idle.png").exists():
        subprocess.run([sys.executable, "scripts/make_placeholders.py"], check=True)
