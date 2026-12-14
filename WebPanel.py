from PySide6.QtWidgets import QWidget, QProgressBar, QVBoxLayout, QHBoxLayout
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEnginePage
from PySide6.QtCore import QUrl

from WidgetConstructor import construct_button

from BrowserProfile import get_profile

class WebPanel(QWidget):
    def __init__(self, default_page="https://google.com", default_page_name = ""):
        super().__init__()
        
        self.view = QWebEngineView()
        self.browser = QWebEnginePage(get_profile(), self.view)
        self.view.setPage(self.browser)
        self.browser.setUrl(QUrl(default_page))
        
        
        self.toolbar = QHBoxLayout()
        
        return_to_default_label = default_page_name if default_page_name else 'default'
        self.return_to_default_page = construct_button(
            text = f"Return to {return_to_default_label}", 
            command = lambda: self.browser.setUrl(QUrl(default_page)),
            tooltip = f"Return to {return_to_default_label}"
        )
        self.save_html_button = construct_button("Save html", lambda: self.view.page().toHtml(self.save_html), "Save the html of the current site")
        self.back_button = construct_button("◀", self.back, "Back")
        self.forward_button = construct_button("▶", self.forward, "Forward")
        self.reload_button = construct_button("⟳", self.reload, "Reload")
        
        self.toolbar.addWidget(self.back_button)
        self.toolbar.addWidget(self.forward_button)
        self.toolbar.addStretch()
        self.toolbar.addWidget(self.return_to_default_page)
        self.devtools_view = None
        if True:
            self.devtools_button = construct_button("DevTools", self.open_devtools, "Open DevTools")
            self.toolbar.addWidget(self.devtools_button)
        self.toolbar.addStretch()
        self.toolbar.addWidget(self.reload_button)

        
        self.progress = QProgressBar()
        self.progress.setFixedHeight(3)
        self.progress.setTextVisible(False)
        self.browser.loadProgress.connect(self.progress.setValue)
        self.browser.loadFinished.connect(lambda _: self.progress.setValue(0))

        main_vertical_layout = QVBoxLayout(self)
        main_vertical_layout.addLayout(self.toolbar)
        main_vertical_layout.addWidget(self.progress)
        main_vertical_layout.addWidget(self.view)
        
    def back(self):
        if self.browser.history().canGoBack():
            self.browser.history().back()
            
    def forward(self):
        if self.browser.history().canGoForward():
            self.browser.history().forward()
            
    def reload(self):
        self.browser.triggerAction(QWebEnginePage.WebAction.Reload)
                
    def open_devtools(self):
        if self.devtools_view is None:
            self.devtools_view = QWebEngineView()
            self.devtools_view.setWindowTitle("DevTools")
            self.devtools_view.resize(1000, 700)
            self.browser.setDevToolsPage(self.devtools_view.page())
        self.devtools_view.show()
        self.devtools_view.raise_()