import sys

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont
from MainWindow import MainWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setFont(QFont("Helvetica", 10))
    app.setOrganizationName("SCBO")
    app.setApplicationName("OliverWeeder")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())