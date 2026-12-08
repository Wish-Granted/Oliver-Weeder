from AutomatedWebPanel import AutomatedWebPanel

from PySide6.QtCore import Signal

class CirculationDeskPanel(AutomatedWebPanel):
    return_ready = Signal() 
    
    CIRCULATION_DESK_URL = "https://librarya.bne.catholic.edu.au/oliver/circulation/circulationDesk/dialog.do"
    
    def __init__(self):
        super().__init__(self.CIRCULATION_DESK_URL, "Circulation Desk")
        self.browser.loadFinished.connect(self.on_page_loaded)

    def on_page_loaded(self, ok):
        self.click(self.BY_XPATH, '//*[@id="returnButton"]/button', lambda ok: self.return_ready.emit())