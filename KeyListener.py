import sys
import logging
import unicodedata
from PySide6.QtCore import QObject, Signal, QSettings
from PySide6.QtWidgets import QApplication, QLabel

# macOS virtual key codes -> names (same naming as pynput's Key.<name>)
MAC_SPECIAL_KEYS = {
    36: "enter", 76: "enter", 48: "tab", 49: "space", 51: "backspace",
    53: "esc", 117: "delete", 114: "insert",
    123: "left", 124: "right", 125: "down", 126: "up",
    115: "home", 119: "end", 116: "page_up", 121: "page_down",
    122: "f1", 120: "f2", 99: "f3", 118: "f4", 96: "f5", 97: "f6",
    98: "f7", 100: "f8", 101: "f9", 109: "f10", 103: "f11", 111: "f12",
    105: "f13", 107: "f14", 113: "f15", 106: "f16", 64: "f17",
    79: "f18", 80: "f19", 90: "f20",
}


def mac_key_name(event):
    code = event.keyCode()
    if code in MAC_SPECIAL_KEYS:
        return MAC_SPECIAL_KEYS[code]
    chars = event.charactersIgnoringModifiers() or ""
    # skip control chars and private-use chars (what F-keys/arrows report)
    if len(chars) == 1 and unicodedata.category(chars) not in ("Cc", "Co", "Cn"):
        return chars.lower()
    return f"keycode_{code}"


class KeyListener(QObject):
    key_pressed = Signal(str)
    keybind_pressed = Signal()

    DEFAULT_KEYBIND = "f12"
    changing_keybind = False

    def __init__(self):
        super().__init__()
        self._monitors = []
        self._listener = None
        self.keybind = QSettings().value("keybind", self.DEFAULT_KEYBIND, type=str)

    def start(self):
        if sys.platform == "darwin":
            from AppKit import NSEvent, NSEventMaskKeyDown
            from ApplicationServices import AXIsProcessTrustedWithOptions, kAXTrustedCheckOptionPrompt

            # Needed to see keys in other apps and to send Cmd+C to them.
            # Shows the system prompt if access hasn't been granted.
            if not AXIsProcessTrustedWithOptions({kAXTrustedCheckOptionPrompt: True}):
                logging.getLogger(__name__).warning("Accessibility permission not granted")

            def global_handler(event):      # other apps
                if self.changing_keybind:
                    self.key_pressed.emit(mac_key_name(event))
                elif mac_key_name(event) == self.keybind:
                    self.keybind_pressed.emit()

            def local_handler(event):       # this app
                if self.changing_keybind:
                    self.key_pressed.emit(mac_key_name(event))
                elif mac_key_name(event) == self.keybind:
                    self.keybind_pressed.emit()
                return event                # don't swallow the keystroke

            self._monitors = [
                NSEvent.addGlobalMonitorForEventsMatchingMask_handler_(
                    NSEventMaskKeyDown, global_handler),
                NSEvent.addLocalMonitorForEventsMatchingMask_handler_(
                    NSEventMaskKeyDown, local_handler),
            ]
        else:
            from pynput import keyboard

            def on_press(key):
                char = getattr(key, "char", None)
                if char and char.isprintable():
                    name = char.lower()
                elif hasattr(key, "name"):
                    name = key.name         # "f12", "enter", "space", ...
                else:
                    name = f"vk_{getattr(key, 'vk', '?')}"
                if self.changing_keybind:
                    self.key_pressed.emit(name)
                elif name == self.keybind:
                    self.keybind_pressed.emit()

            self._listener = keyboard.Listener(on_press=on_press)
            self._listener.start()

    def stop(self):
        if sys.platform == "darwin":
            from AppKit import NSEvent
            for m in self._monitors:
                NSEvent.removeMonitor_(m)
            self._monitors = []
        elif self._listener is not None:
            self._listener.stop()