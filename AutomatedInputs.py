import sys

from pynput import keyboard

import pyperclip

keyboard_contorller = keyboard.Controller()

def copy_selected_text():
    with keyboard_contorller.pressed(control_or_command()): 
        keyboard_contorller.press("c")
        keyboard_contorller.release("c")
    return pyperclip.paste()

def control_or_command():
    if sys.platform == "darwin":
        return keyboard.Key.cmd
    return keyboard.Key.ctrl