from pathlib import Path

from PySide6.QtWebEngineCore import QWebEngineScript

from WebPanel import WebPanel

class AutomatedWebPanel(WebPanel):
    def __init__(self, default_page="https://google.com", default_page_name = ""):
        super().__init__(default_page, default_page_name)
        
        self.WORLD = QWebEngineScript.ScriptWorldId.ApplicationWorld.value
        self.initialise_script()
    
    def initialise_script(self):
        script = QWebEngineScript()
        script.setName("AutomatedWebPanel")
        script.setSourceCode(Path("AutomatedWebPanel.js").read_text(encoding="utf-8"))
        script.injectionPoint(QWebEngineScript.InjectionPoint.DocumentReady)
        script.setWorldId(self.WORLD)
        script.setRunsOnSubFrames(False)
        self.browser.scripts().insert(script)