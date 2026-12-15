import sys

from pynput import keyboard

import pyperclip

import time

keyboard_controller = keyboard.Controller()

def copy_selected_text():
    old_clipboard = pyperclip.paste()
    pyperclip.copy("")
    with keyboard_controller.pressed(control_or_command()): 
        keyboard_controller.tap("c")
    start = time.perf_counter()
    while not pyperclip.paste():
        if time.perf_counter() - start >= 0.5:
            return "timeout"
        pyperclip.paste()
    pyperclip.copy(old_clipboard)
    return pyperclip.paste()

def control_or_command():
    if sys.platform == "darwin":
        return keyboard.Key.cmd
    return keyboard.Key.ctrl