from PySide6.QtWidgets import QPushButton
    
def construct_button(text, command, tooltip=None) -> QPushButton:
    button = QPushButton()
    button.setText(text)
    button.setToolTip(tooltip)
    button.clicked.connect(command)
    return button