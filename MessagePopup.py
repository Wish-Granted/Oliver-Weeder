from PySide6.QtWidgets import QMessageBox

def show_error(parent, message):
    QMessageBox.critical(parent, "Error", f"{message}")
    
def show_info(parent, title, message):
    QMessageBox.information(parent, title, f"{message}")