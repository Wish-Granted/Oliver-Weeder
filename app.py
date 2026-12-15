import sys

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from PySide6.QtCore import QStandardPaths, QTimer
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont
from MainWindow import MainWindow

from SQLiteWeededItemRepository import SQLiteWeededItemRepository

from MacPermissions import ensure_mac_permissions

def setup_logging(debug=False):
    log_dir = Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppDataLocation)) / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    fmt = logging.Formatter("%(asctime)s %(levelname)-7s %(name)s: %(message)s")

    file_handler = RotatingFileHandler(log_dir / "oliver_weeder.log", maxBytes=1_000_000, backupCount=3, encoding="utf-8")
    file_handler.setFormatter(fmt)

    console = logging.StreamHandler()
    console.setFormatter(fmt)

    root = logging.getLogger()
    root.setLevel(logging.DEBUG if debug else logging.INFO)
    root.addHandler(file_handler)
    root.addHandler(console)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setFont(QFont("Helvetica"))
    app.setOrganizationName("SCBO")
    app.setApplicationName("OliverWeeder")
    setup_logging(debug="--debug" in sys.argv)
    weeded_item_repository = SQLiteWeededItemRepository()
    window = MainWindow(weeded_item_repository)
    window.show()
    QTimer.singleShot(1000, ensure_mac_permissions)
    sys.exit(app.exec())