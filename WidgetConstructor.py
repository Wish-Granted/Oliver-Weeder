from PySide6.QtWidgets import QPushButton, QSizePolicy
    
def construct_button(text, command, tooltip=None) -> QPushButton:
    button = QPushButton()
    button.setText(text)
    button.setToolTip(tooltip if tooltip else text)
    button.clicked.connect(command)
    button.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
    return button
