from AutomatedWebPanel import AutomatedWebPanel

class WeedManagementPanel(AutomatedWebPanel):
    
    WEEDING_URL = "https://librarya.bne.catholic.edu.au/oliver/cataloguing/weeding/item.do"
    
    def __init__(self):
        super().__init__(self.WEEDING_URL, "Weeding")