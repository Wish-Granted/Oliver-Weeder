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
        
    def return_item(self, barcode, callback=None):
        self.type_and_enter(self.BY_ID, "circDeskUserText", f"{barcode}", callback)
        
    def get_last_returned_title(self, callback=None):
        self.get_text(self.BY_XPATH, '//*[@id="returnsTable"]/tbody/tr[2]/td[2]/div', lambda text: print(f"Returned Item Title: {text}"))
        
    def get_last_returned_barcode(self, callback=None):
        self.get_text(self.BY_XPATH, '//*[@id="returnsTable"]/tbody/tr[2]/td[3]/div', lambda text: print(f"Returned Item Barcode: {text}"))
        
    def get_last_returned_image_src(self, callback=None):
        self.get_image_src(self.BY_XPATH, '//*[@id="returnsTable"]/tbody/tr[2]/td[1]/img', lambda src: print(f"Returned Item Image Src: {src}"))
        
    def get_last_returned_information(self):
        self.get_last_returned_title()
        self.get_last_returned_barcode()
        self.get_last_returned_image_src()