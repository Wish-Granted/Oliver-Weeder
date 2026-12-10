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
        self.login_panel.hide() # hiding instead of deleting prevents the duplicate window popup somtimes?
        
        self.menu_thirds = QHBoxLayout()

        col1 = QLabel("third1!")
        col1.setStyleSheet(f"border: 1px solid #333;")
        self.menu_thirds.addWidget(col1, 1)

        
        self.column2 = QVBoxLayout()
        self.column2.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.listener = KeyListener()
        self.listener.keybind_pressed.connect(self.weed_selected_text)
        self.listener.start()

        self.weed_selected = QHBoxLayout()
        self.weed_selected_prompt1 = QLabel("Highlight a barcode and press ")
        self.change_weed_selected_keybind = construct_button(f"  {self.listener.keybind}  ", self.change_keybind, "Change keybind")
        self.change_weed_selected_keybind.setStyleSheet("QPushButton { padding: 0px; margin: 0px; }")
        self.weed_selected_prompt2 = QLabel(" to return and weed")
        self.weed_selected.addWidget(self.weed_selected_prompt1)
        self.weed_selected.addWidget(self.change_weed_selected_keybind)
        self.weed_selected.addWidget(self.weed_selected_prompt2)
        self.weed_selected.setSpacing(0)

        self.weed_upload = QHBoxLayout()
        self.weed_upload_prompt = QLabel("Weed a bunch of items at once:")
        self.upload_file = construct_button(f"Upload file", self.do_weed_upload, "Change keybind")
        self.weed_upload.addWidget(self.weed_upload_prompt)
        self.weed_upload.addWidget(self.upload_file)

        self.manual_barcode_input = QHBoxLayout()
        self.barcode_input = QLineEdit()
        self.barcode_input.setPlaceholderText("Enter a barcode manually")
        self.confirm_manual_weed = construct_button("Enter", lambda: self.return_and_weed_item(self.barcode_input.text(), lambda results: print(results)), "Return and weed inputted barcode")
        self.manual_barcode_input.addWidget(self.barcode_input)
        self.manual_barcode_input.addWidget(self.confirm_manual_weed)

        self.column2.addStretch(2)
        self.column2.addLayout(self.weed_selected, 1)
        self.column2.setAlignment(self.weed_selected, Qt.AlignmentFlag.AlignHCenter)
        self.column2.addStretch(1)
        self.column2.addLayout(self.weed_upload, 1)
        self.column2.setAlignment(self.weed_upload, Qt.AlignmentFlag.AlignHCenter)
        self.column2.addStretch(1)
        self.column2.addLayout(self.manual_barcode_input, 1)
        self.column2.setAlignment(self.weed_upload, Qt.AlignmentFlag.AlignHCenter)
        self.column2.addStretch(2)
        
        self.menu_thirds.addLayout(self.column2, 1)

        
        col3 = QLabel("third3!")
        col3.setStyleSheet(f"border: 1px solid #333;")
        self.menu_thirds.addWidget(col3, 1)
        
        self.main_vertical_layout.addLayout(self.menu_thirds, 1)
        
        self.web_panels = QHBoxLayout()
        
        self.circulation_desk = CirculationDeskPanel()
        self.weed_management = WeedManagementPanel()
        self.web_panels.addWidget(self.circulation_desk)
        self.web_panels.addWidget(self.weed_management)
        
        self.main_vertical_layout.addLayout(self.web_panels, 2)
    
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

    def do_weed_upload(self):
        ...