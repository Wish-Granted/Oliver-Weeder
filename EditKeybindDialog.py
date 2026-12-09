from PySide6.QtWidgets import QDialog, QHBoxLayout, QVBoxLayout, QLabel, QPushButton
from PySide6.QtCore import Qt

from KeyListener import KeyListener

from WidgetConstructor import construct_button

class EditKeybindDialog(QDialog):
    def __init__(self, parent=None, current_keybind=KeyListener.keybind):
        super().__init__(parent)
        
        self.last_keystroke = KeyListener.keybind
        
        self.setWindowTitle("Set Keybind")
        self.setFixedSize(300, 150)
        
        main_layout = QVBoxLayout(self)
        
        self.prompt = QLabel("Press any key...")
        self.prompt.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.key_label = QLabel(current_keybind or "None")
        self.key_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        main_layout.addWidget(self.prompt)
        main_layout.addWidget(self.key_label)

        buttons = QHBoxLayout()

        self.save_button = construct_button("Save", self.accept, "Save Keybind change")
        self.cancel_button = construct_button("Cancel", self.reject, "Cancel keybind change")

        buttons.addWidget(self.save_button)
        buttons.addWidget(self.cancel_button)

        main_layout.addLayout(buttons)
        
    def change_last_keystroke(self, key):
        self.last_keystroke = key
        self.key_label.setText(key)