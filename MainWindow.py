from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QDialog, QLineEdit
from PySide6.QtCore import Qt

from OliverLoginPanel import OliverLoginPanel
from CirculationDeskPanel import CirculationDeskPanel
from WeedManagementPanel import WeedManagementPanel

from WidgetConstructor import construct_button

from KeyListener import KeyListener
from EditKeybindDialog import EditKeybindDialog
from AutomatedInputs import copy_selected_text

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

        col1 = QLabel("third1!")
        col1.setStyleSheet(f"border: 1px solid #333;")
        self.menu_thirds.addWidget(col1, 1)
        
        self.middle_third = QVBoxLayout()
        self.listener = KeyListener()
        self.listener.keybind_pressed.connect(lambda: print("Keybind pressed!"))
        self.listener.start()

        self.third2label = QLabel("third2!")

        self.manual_barcode_input = QHBoxLayout()
        self.barcode_input = QLineEdit()
        self.confirm_manual_weed = construct_button("Enter", lambda: self.return_and_weed_item(self.barcode_input.text(), lambda results: print(results)), "Return and weed inputted barcode")
        self.manual_barcode_input.addWidget(self.barcode_input)
        self.manual_barcode_input.addWidget(self.confirm_manual_weed)
        
        self.middle_third.addWidget(self.third2label)
        self.middle_third.addLayout(self.manual_barcode_input)
        self.menu_thirds.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.menu_thirds.addLayout(self.middle_third, 1)
        #construct_button("change keybind", self.change_keybind, "pls work!"), 1
        col3 = QLabel("third3!")
        col3.setStyleSheet(f"border: 1px solid #333;")
        self.menu_thirds.addWidget(col3, 1)
        
        self.main_vertical_layout.addLayout(self.menu_thirds)
        
        self.web_panels = QHBoxLayout()
        
        self.circulation_desk = CirculationDeskPanel()
        self.weed_management = WeedManagementPanel()
        self.web_panels.addWidget(self.circulation_desk)
        self.web_panels.addWidget(self.weed_management)
        
        # self.main_vertical_layout.addWidget(construct_button("return e02468", lambda: self.circulation_desk.return_item("e02468", lambda ok: print(f"return success: {ok}")), "return e02468?!?!? pls work"))
        # self.main_vertical_layout.addWidget(construct_button("weed e02468", lambda: self.weed_management.append_weed_input_text("e02468", lambda ok: print(f"weed success: {ok}")), "weed e02468?!?!? pls work"))
        # self.main_vertical_layout.addWidget(construct_button("get text title", lambda: self.circulation_desk.get_last_returned_information(lambda results: print(results))))
        #self.main_vertical_layout.addWidget(construct_button("return and weed!", lambda: self.return_and_weed_item("e02468", lambda results: print(results))))
        
        self.main_vertical_layout.addLayout(self.web_panels)
    
    def change_keybind(self):
        self.listener.changing_keybind = True
        dialog = EditKeybindDialog(self, self.listener.keybind)
        
        self.listener.key_pressed.connect(dialog.change_last_keystroke)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.listener.keybind = dialog.last_keystroke
            print(f"Keybind changed to {self.listener.keybind}")
        
        self.listener.changing_keybind = False

    def weed_selected_text(self):
        barcode = copy_selected_text()
        self.return_and_weed_item(barcode, lambda results: print(results))

    def return_and_weed_item(self, barcode, callback=None):
        def weed_item():
            self.weed_management.append_weed_input_text(barcode, lambda ok: return_item())

        def return_item():
            self.circulation_desk.return_item_and_get_info(barcode, lambda results: callback(results))

        weed_item()
