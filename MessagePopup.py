from PySide6.QtWidgets import QMessageBox

def show_error(parent, message):
    QMessageBox.critical(parent, "Error", f"{message}")
    
def show_info(parent, title, message):
    QMessageBox.information(parent, title, f"{message}")
    
def ask(parent, title, message):
    if QMessageBox.question(parent, title, message) == QMessageBox.Yes:
        return True
    return False