from pathlib import Path

import json, itertools

from PySide6.QtWebEngineCore import QWebEngineScript
from PySide6.QtCore import QTimer

from WebPanel import WebPanel

from Resources import resource_path

class AutomatedWebPanel(WebPanel):
    BY_ID = "id"
    BY_NAME = "name"
    BY_CSS = "css"
    BY_XPATH = "xpath"
    
    WAIT_FOR_ELEMENT_PRESENCE = "presence"
    WAIT_FOR_ELEMENT_VISIBLE = "visible"
    WAIT_FOR_ELEMENT_CLICKABLE= "clickable"
    WAIT_FOR_ELEMENT_ABSENT = "absent"
    WAIT_FOR_COUNT_ABOVE = "countAbove"
    WAIT_FOR_IMAGE_READY = "imageReady"
    
    def __init__(self, default_page="https://google.com", default_page_name = ""):
        super().__init__(default_page, default_page_name)
        
        self.WORLD = QWebEngineScript.ScriptWorldId.ApplicationWorld.value
        self.initialise_script()
        
        self.ids = itertools.count(1)
    
    def initialise_script(self):
        script = QWebEngineScript()
        script.setName("AutomatedWebPanel")
        script.setSourceCode(resource_path("AutomatedWebPanel.js").read_text(encoding="utf-8"))
        script.setInjectionPoint(QWebEngineScript.InjectionPoint.DocumentReady)
        script.setWorldId(self.WORLD)
        script.setRunsOnSubFrames(False)
        self.browser.scripts().insert(script)
    
    def call(self, method, *args, callback=None):
        arglist = ", ".join(json.dumps(a) for a in args)
        js = f"window.AutomatedWebPanel?.{method}({arglist})"
        self.browser.runJavaScript(js, self.WORLD, callback or (lambda result: None))

    def count(self, by, value, callback=None):
        self.call("count", by, value, callback=callback)
    
    def exists(self, by, value, callback=None):
        self.call("exists", by, value, callback=callback)
    
    def click(self, by, value, callback=None):
        self.call("click", by, value, callback=callback)
        
    def hover(self, by, value, callback=None):
        self.call("hover", by, value, callback=callback)
        
    def set_value(self, by, value, text, callback=None):
        self.call("setValue", by, value, text, callback=callback)
        
    def press_enter(self, by, value, callback=None):
        self.call("pressEnter", by, value, callback=callback)
        
    def type_and_enter(self, by, value, text, callback=None):
        self.call("typeAndEnter", by, value, text, callback=callback)
        
    def select_by_value(self, by, value, option_value, callback=None):
        self.call("selectByValue", by, value, option_value, callback=callback)
        
    def get_text(self, by, value, callback=None):
        self.call("getText", by, value, callback=callback)
        
    def get_image_src(self, by, value, callback=None):
        self.call("getImageSrc", by, value, callback=callback)
        
    def remove(self, by, value, callback=None):
        self.call("remove", by, value, callback=callback)
        
    def remove_all(self, by, value, callback=None):
        self.call("removeAll", by, value, callback=callback)
        
    def poll(self, token, callback=None):
        self.call("poll", token, callback=callback)
        
    def clear(self, token, callback=None):
        self.call("clear", token, callback=callback)
    
    def wait_for(self, by, value, callback, mode=WAIT_FOR_ELEMENT_PRESENCE, timeout_ms = 0, poll_ms = 50, extra=None):
        """callback receives 'done', 'timeout', 'error: ...', or 'lost'."""
        token = f"w{next(self.ids)}"
        finished = False
        
        timer = QTimer(self)
        timer.setInterval(poll_ms)
        
        def on_poll(result):
            nonlocal finished
            if finished or result == "pending":
                return
            finished = True
            timer.stop()
            timer.deleteLater()
            self.clear(token)
            callback("lost" if result in [None, "unknown"] else result)
            
        timer.timeout.connect(lambda: self.poll(token, callback=on_poll))
        self.call("wait", token, by, value, mode, timeout_ms, extra)
        timer.start()