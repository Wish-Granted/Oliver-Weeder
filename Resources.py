import sys
from pathlib import Path

def _base_dir() -> Path:
    # when frozen with PyInstaller, bundled files are unpacked to sys._MEIPASS
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    return Path(__file__).resolve().parent

BASE_DIR = _base_dir()

def resource_path(name: str) -> Path:
    return BASE_DIR / name