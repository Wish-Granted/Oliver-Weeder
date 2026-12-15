import sys

from pynput import keyboard

import pyperclip

import time

keyboard_controller = keyboard.Controller()

def copy_selected_text():
    if sys.platform == "darwin":
        from AppKit import NSPasteboard, NSPasteboardTypeString
        pb = NSPasteboard.generalPasteboard()
        old = pb.stringForType_(NSPasteboardTypeString)
        count = pb.changeCount()
        with keyboard_controller.pressed(keyboard.Key.cmd):
            keyboard_controller.tap("c")
        start = time.perf_counter()
        while pb.changeCount() == count:
            if time.perf_counter() - start >= 0.5:
                return "timeout"
            time.sleep(0.01)
        text = pb.stringForType_(NSPasteboardTypeString) or ""
        pb.clearContents()
        if old:
            pb.setString_forType_(old, NSPasteboardTypeString)
        return text
    old_clipboard = pyperclip.paste()
    pyperclip.copy("")
    with keyboard_controller.pressed(control_or_command()): 
        keyboard_controller.tap("c")
    start = time.perf_counter()
    while not pyperclip.paste():
        if time.perf_counter() - start >= 0.5:
            return "timeout"
    barcode = pyperclip.paste()
    pyperclip.copy(old_clipboard)
    return barcode

def control_or_command():
    if sys.platform == "darwin":
        return keyboard.Key.cmd
    return keyboard.Key.ctrl