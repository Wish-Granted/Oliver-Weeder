from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout

from OliverLoginPanel import OliverLoginPanel
from CirculationDeskPanel import CirculationDeskPanel
from WeedManagementPanel import WeedManagementPanel

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Oliver Weeder")
        self.resize(1024, 768)
        
        self.central_widget = QWidget()
        self.v_layout = QVBoxLayout(self.central_widget)
        
        self.login_panel = OliverLoginPanel()
        self.login_panel.login_succeeded.connect(self.on_login_succeeded)
        self.v_layout.addWidget(self.login_panel)
        
        self.setCentralWidget(self.central_widget)
        
    def on_login_succeeded(self):
        self.v_layout.removeWidget(self.login_panel)
        self.login_panel.deleteLater()
        
        self.h_layout = QHBoxLayout()
        
        self.h_layout.addWidget(CirculationDeskPanel())
        self.h_layout.addWidget(WeedManagementPanel())
        
        self.v_layout.addLayout(self.h_layout)