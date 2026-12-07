from PySide6.QtWidgets import QWidget, QProgressBar, QVBoxLayout, QHBoxLayout
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEnginePage
from PySide6.QtCore import QUrl

from WidgetConstructor import construct_button

class WebPanel(QWidget):
    def __init__(self, default_page="https://google.com", default_page_name = ""):
        super().__init__()
        

        self.profile = QWebEngineProfile("DefaultProfile", self)
        self.profile.setPersistentStoragePath("./browser_data")
        self.profile.setCachePath("./browser_cache") 
        self.profile.setPersistentCookiesPolicy(QWebEngineProfile.PersistentCookiesPolicy.ForcePersistentCookies)
        
        self.view = QWebEngineView()
        self.browser = QWebEnginePage(self.profile, self.view)
        self.view.setPage(self.browser)
        self.browser.setUrl(QUrl(default_page))
        
        
        self.toolbar = QHBoxLayout()
        
        self.return_to_default_page = construct_button(
            text = f"Return to {default_page_name if default_page_name else "default"}", 
            command = lambda: self.browser.setUrl(default_page),
            tooltip = "Reload"
        )
        self.back_button = construct_button("◀", self.back, "Back")
        self.forward_button = construct_button("▶", self.forward, "Forward")
        self.reload_button = construct_button("⟳", self.reload, "Reload")
        
        self.toolbar.addWidget(self.back)
        self.toolbar.addWidget(self.forward)
        self.toolbar.addStretch()
        self.toolbar.addWidget(self.return_to_default_page)
        self.toolbar.addStretch()
        self.toolbar.addWidget(self.reload)

        
        self.progress = QProgressBar()
        self.progress.setFixedHeight(3)
        self.progress.setTextVisible(False)
        self.browser.loadProgress.connect(self.progress.setValue)
        self.browser.loadFinished.connect(lambda _: self.progress.setValue(0))

        main_vertical_layout = QVBoxLayout(self)
        main_vertical_layout.addLayout(self.toolbar)
        main_vertical_layout.addWidget(self.progress)
        main_vertical_layout.addWidget(self.browser)
        
    def back(self):
        if self.browser.history().canGoBack():
            self.browser.history().back()
            
    def forward(self):
        if self.browser.history().canGoBack():
            self.browser.history().forward()
            
    def reload(self):
        self.browser.triggerAction(QWebEnginePage.WebAction.Reload)