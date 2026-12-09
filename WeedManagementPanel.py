from AutomatedWebPanel import AutomatedWebPanel

class WeedManagementPanel(AutomatedWebPanel):
    
    WEEDING_URL = "https://librarya.bne.catholic.edu.au/oliver/cataloguing/weeding/item.do"
    
    def __init__(self):
        super().__init__(self.WEEDING_URL, "Weeding")
    
    def get_weed_input_text(self, callback=None):
        self.get_text(self.BY_ID, "weedItemForm_barcodes", callback)
    
    def set_weed_input_text(self, text, callback=None):
        self.set_value(self.BY_ID, "weedItemForm_barcodes", f"{text}\n", callback)
        
    def append_weed_input_text(self, barcode, callback=None):
        self.get_weed_input_text(callback=lambda text: self.set_weed_input_text(f"{text}{barcode}", callback))