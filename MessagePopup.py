from PySide6.QtWidgets import QMessageBox

def show_error(parent, message):
    QMessageBox.critical(parent, "Error", f"{message}")