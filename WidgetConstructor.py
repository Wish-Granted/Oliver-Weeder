from PySide6.QtWidgets import QToolButton
    
def construct_button(text, command, tooltip=None) -> QToolButton:
    button = QToolButton()
    button.setText(text)
    button.setToolTip(tooltip)
    button.setAutoRaise(True)
    button.clicked.connect(command)
    return button