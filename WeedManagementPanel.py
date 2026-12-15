from AutomatedWebPanel import AutomatedWebPanel

import logging
from urllib.parse import urlsplit

log = logging.getLogger(__name__)

class WeedManagementPanel(AutomatedWebPanel):
    weeding_ready = False
    
    WEEDING_URL = "https://librarya.bne.catholic.edu.au/oliver/cataloguing/weeding/item.do"
    
    IGNORE_DUPLICATE_WINDOW_WARNING_ID = "dialogButton_Ignore"
    PAGE_HEADER_XPATH = "/html/body/div[1]"
    SIDEBAR_VISIBILITY_TOGGLE_ID = "navbar_unpin"
    
    def __init__(self):
        super().__init__(self.WEEDING_URL, "Weeding")
        self.browser.loadFinished.connect(self.on_page_loaded)

    def set_weeding_ready(self, ok):
        self.weeding_ready = ok

    def on_page_loaded(self, ok):
        self.set_weeding_ready(ok)
        self.wait_for(
            self.BY_ID,
            self.IGNORE_DUPLICATE_WINDOW_WARNING_ID,
            lambda ok: self.click(
                self.BY_ID, 
                self.IGNORE_DUPLICATE_WINDOW_WARNING_ID, 
                lambda ok: log.debug(f"Duplicate window warning clicked: {ok}")
                ) if ok == "done" else None, 
            self.WAIT_FOR_ELEMENT_CLICKABLE
            )
        self.remove(self.BY_XPATH, self.PAGE_HEADER_XPATH, lambda ok: log.debug(f"Removed circulation desk header: {ok}"))
        self.click(self.BY_ID, self.SIDEBAR_VISIBILITY_TOGGLE_ID, lambda ok: log.debug(f"Clicked sidebar visibility toggle: {ok}"))
    
    def get_weed_input_text(self, callback=None):
        self.get_text(self.BY_ID, "weedItemForm_barcodes", callback)
    
    def set_weed_input_text(self, text, callback=None):
        self.set_value(self.BY_ID, "weedItemForm_barcodes", f"{text}\n", callback)
        
    def append_weed_input_text(self, barcode, callback=None):
        self.get_weed_input_text(callback=lambda text: self.set_weed_input_text(f"{text}{barcode}", callback))