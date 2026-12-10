import sys

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont
from MainWindow import MainWindow

from SQLiteWeededItemRepository import SQLiteWeededItemRepository

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setFont(QFont("Helvetica", 10))
    app.setOrganizationName("SCBO")
    app.setApplicationName("OliverWeeder")
    weeded_item_repository = SQLiteWeededItemRepository()
    window = MainWindow(weeded_item_repository)
    window.show()
    sys.exit(app.exec())