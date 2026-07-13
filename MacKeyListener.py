"""Created by claude because i couldnt work out how to stop it from crashing on mac when making a pynput listener :)"""


import AppKit
import threading

# macOS virtual key codes for function/special keys
KEY_CODE_MAP = {
    122: "f1",  120: "f2",  99: "f3",  118: "f4",
    96:  "f5",  97:  "f6",  98:  "f7",  100: "f8",
    101: "f9",  109: "f10", 103: "f11", 111: "f12",
    36:  "return", 53: "escape", 49: "space",
    51:  "backspace", 126: "up", 125: "down",
    123: "left",    124: "right",
}

class MacKeyListener:
    """
    Global key listener for macOS using an NSEvent global monitor.

    IMPORTANT: global monitors only fire if the process (Terminal, your
    IDE, or the bundled .app) has been granted Accessibility permission in
    System Settings > Privacy & Security > Accessibility. Without it, no
    exception is raised - the monitor is simply created but never invoked -
    so `on_permission_error` is called with a friendly message the first
    time we detect this (no callback firing within a grace period is NOT
    checked automatically here since that's ambiguous with "no keys
    pressed"; instead we surface any exception raised while creating the
    monitor itself).
    """

    def __init__(self, on_press_callback, on_error_callback=None):
        self._callback = on_press_callback
        self._on_error_callback = on_error_callback
        self._monitor = None
        self._thread = None

    def start(self):
        def run():
            try:
                # A live NSApplication instance is required for global event
                # monitors to behave reliably - without this, monitors can
                # silently fail to fire (or misbehave) depending on macOS
                # version, since there's no app context/run loop backing them.
                AppKit.NSApplication.sharedApplication()

                self._monitor = AppKit.NSEvent.addGlobalMonitorForEventsMatchingMask_handler_(
                    AppKit.NSEventMaskKeyDown, self._handle
                )

                if self._monitor is None and self._on_error_callback:
                    self._on_error_callback(
                        "Couldn't start the global key listener. Grant "
                        "Accessibility permission to this app in "
                        "System Settings > Privacy & Security > Accessibility, "
                        "then restart."
                    )

                AppKit.NSRunLoop.currentRunLoop().run()  # blocks — keep on its own thread
            except Exception as e:
                if self._on_error_callback:
                    self._on_error_callback(f"Key listener failed to start: {e}")

        self._thread = threading.Thread(target=run, daemon=True)
        self._thread.start()

    def _handle(self, event):
        try:
            key_code = event.keyCode()
            if key_code in KEY_CODE_MAP:
                key_name = KEY_CODE_MAP[key_code]
            else:
                chars = event.charactersIgnoringModifiers()
                key_name = chars.lower() if chars else None

            if key_name:
                # NOTE: this callback runs on this listener's own background
                # thread, NOT the Tkinter main thread. Any Tk/CTk GUI calls
                # inside the callback must be marshalled back to the main
                # thread (e.g. via root.after(0, ...)) - doing GUI work
                # directly here is what crashes the app on macOS.
                self._callback(key_name)
        except Exception:
            # Never let an exception escape the AppKit callback - doing so
            # can tear down the monitor/run loop and take the whole app
            # (or just silently kill listening) with it.
            pass

    def stop(self):
        if self._monitor:
            AppKit.NSEvent.removeMonitor_(self._monitor)
            self._monitor = None