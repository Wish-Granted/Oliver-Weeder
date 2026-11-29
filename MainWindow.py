from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout

from WebPanel import WebPanel

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Oliver Weeder")
        self.resize(1024, 768)
        
        central_widget = QWidget()
        v_layout = QVBoxLayout(central_widget)
        
        v_layout.addWidget(WebPanel(default_page = "https://wish-granted.com", default_page_name="the coolest page ever"))
        
        self.setCentralWidget(central_widget)