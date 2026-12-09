from AutomatedWebPanel import AutomatedWebPanel

from PySide6.QtCore import Signal

class CirculationDeskPanel(AutomatedWebPanel):
    return_ready = Signal() 
    
    CIRCULATION_DESK_URL = "https://librarya.bne.catholic.edu.au/oliver/circulation/circulationDesk/dialog.do"
    
    def __init__(self):
        super().__init__(self.CIRCULATION_DESK_URL, "Circulation Desk")
        self.browser.loadFinished.connect(self.on_page_loaded)

    def on_page_loaded(self, ok):
        #add check for duplicate window warning
        self.wait_for(self.BY_XPATH, '//*[@id="returnButton"]/button', lambda ok: self.click(self.BY_XPATH, '//*[@id="returnButton"]/button', lambda ok: self.return_ready.emit()), self.WAIT_FOR_ELEMENT_CLICKABLE)
        
    def return_item(self, barcode, callback=None):
        self.type_and_enter(self.BY_ID, "circDeskUserText", f"{barcode}", callback)
        
    def get_last_returned_title(self, callback=None):
        self.get_text(self.BY_XPATH, '//*[@id="returnsTable"]/tbody/tr[2]/td[2]/div', callback)
        
    def get_last_returned_barcode(self, callback=None):
        self.get_text(self.BY_XPATH, '//*[@id="returnsTable"]/tbody/tr[2]/td[3]/div', callback)
        
    def get_last_returned_image_src(self, callback=None):
        self.get_image_src(self.BY_XPATH, '//*[@id="returnsTable"]/tbody/tr[2]/td[1]/img', callback)
        
    def get_last_returned_borrower(self, callback=None):
        self.get_text(self.BY_XPATH, '//*[@id="returnsTable"]/tbody/tr[2]/td[5]/div', callback)
        
    def get_last_returned_information(self, callback):
        results = {}

        def get_borrower(borrower):
            results["borrower"] = borrower
            callback(results)

        def get_image(src):
            results["image_src"] = src
            self.get_last_returned_borrower(get_borrower)

        def get_barcode(barcode):
            results["barcode"] = barcode
            self.get_last_returned_image_src(get_image)

        def get_title(title):
            results["title"] = title
            self.get_last_returned_barcode(get_barcode)

        self.get_last_returned_title(get_title)