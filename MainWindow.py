from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QDialog

from OliverLoginPanel import OliverLoginPanel
from CirculationDeskPanel import CirculationDeskPanel
from WeedManagementPanel import WeedManagementPanel

from WidgetConstructor import construct_button

from KeyListener import KeyListener
from EditKeybindDialog import EditKeybindDialog

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Oliver Weeder")
        self.resize(1024, 768)
        
        self.central_widget = QWidget()
        self.main_vertical_layout = QVBoxLayout(self.central_widget)
        
        self.login_panel = OliverLoginPanel()
        self.login_panel.login_succeeded.connect(self.on_login_succeeded)
        self.main_vertical_layout.addWidget(self.login_panel)
        
        self.setCentralWidget(self.central_widget)
        
    def on_login_succeeded(self):
        self.login_panel.hide() # hiding instead of deleting prevents the duplicate window popup
        
        self.menu_thirds = QHBoxLayout()
        
        self.menu_thirds.addWidget(QLabel("third1!"), 1)
        
        
        self.third2label = QLabel("third2!")
        self.listener = KeyListener()
        self.listener.keybind_pressed.connect(lambda: print("Keybind pressed!"))
        self.listener.start()
        self.menu_thirds.addWidget(self.third2label, 1)
        
        
        self.menu_thirds.addWidget(construct_button("change keybind", self.change_keybind, "pls work!"), 1)
        
        self.main_vertical_layout.addLayout(self.menu_thirds)
        
        self.web_panels = QHBoxLayout()
        
        circulation_desk = CirculationDeskPanel()
        weed_management = WeedManagementPanel()
        self.web_panels.addWidget(circulation_desk)
        self.web_panels.addWidget(weed_management)
        
        # self.main_vertical_layout.addWidget(construct_button("return e02468", lambda: circulation_desk.return_item("e02468", lambda ok: print(f"return success: {ok}")), "return e02468?!?!? pls work"))
        # self.main_vertical_layout.addWidget(construct_button("weed e02468", lambda: weed_management.append_weed_input_text("e02468", lambda ok: print(f"weed success: {ok}")), "weed e02468?!?!? pls work"))
        # self.main_vertical_layout.addWidget(construct_button("get text title", lambda: circulation_desk.get_last_returned_information(lambda results: print(results))))
        
        self.main_vertical_layout.addLayout(self.web_panels)
        
    def change_keybind(self):
        self.listener.changing_keybind = True
        dialog = EditKeybindDialog(self, self.listener.keybind)
        
        self.listener.key_pressed.connect(dialog.change_last_keystroke)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.listener.keybind = dialog.last_keystroke
            print(f"Keybind changed to {self.listener.keybind}")
        
        self.listener.changing_keybind = False