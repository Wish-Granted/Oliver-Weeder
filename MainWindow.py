from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout

from OliverLoginPanel import OliverLoginPanel
from CirculationDeskPanel import CirculationDeskPanel
from WeedManagementPanel import WeedManagementPanel

from WidgetConstructor import construct_button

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
        self.login_panel.hide() # hiding instead of deleting prevents the duplicate window popup
        
        self.h_layout = QHBoxLayout()
        
        circulation_desk = CirculationDeskPanel()
        weed_management = WeedManagementPanel()
        self.h_layout.addWidget(circulation_desk)
        self.h_layout.addWidget(weed_management)
        
        self.v_layout.addWidget(construct_button("return e02468", lambda: circulation_desk.return_item("e02468", lambda ok: print(f"return success: {ok}")), "return e02468?!?!? pls work"))
        self.v_layout.addWidget(construct_button("weed e02468", lambda: weed_management.append_weed_input_text("e02468", lambda ok: print(f"weed success: {ok}")), "weed e02468?!?!? pls work"))
        self.v_layout.addWidget(construct_button("get text title", lambda: circulation_desk.get_last_returned_information()))
        
        self.v_layout.addLayout(self.h_layout)