import sys

from pynput import keyboard

import pyperclip

from PySide6.QtWidgets import QApplication, QAbstractItemView, QLabel, QLineEdit
from PySide6.QtWebEngineWidgets import QWebEngineView

import time

keyboard_controller = keyboard.Controller()

def get_selected_text():
    # Inside our own app, ask the widget directly. A synthetic copy can't work here:
    # copy_selected_text() blocks the thread that would have to process it.
    if QApplication.activeWindow() is not None:
        return selected_text_in_app()
    return copy_selected_text()

def selected_text_in_app():
    widget = QApplication.focusWidget()
    while widget is not None:
        if isinstance(widget, (QWebEngineView, QLineEdit, QLabel)):
            return widget.selectedText()
        if isinstance(widget, QAbstractItemView):
            return str(widget.currentIndex().data() or "")
        widget = widget.parentWidget()
    return ""

def copy_selected_text():
    old_clipboard = pyperclip.paste()
    pyperclip.copy("")
    with keyboard_controller.pressed(control_or_command()): 
        keyboard_controller.tap("c")
    start = time.perf_counter()
    while not pyperclip.paste():
        if time.perf_counter() - start >= 0.5:
            pyperclip.copy(old_clipboard)
            return "timeout"
        time.sleep(0.01)
    barcode = pyperclip.paste()
    pyperclip.copy(old_clipboard)
    return barcode

def control_or_command():
    if sys.platform == "darwin":
        return keyboard.Key.cmd
    return keyboard.Key.ctrl