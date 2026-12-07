from AutomatedWebPanel import AutomatedWebPanel

from PySide6.QtCore import QUrl, Signal

class OliverLoginPanel(AutomatedWebPanel):
    login_succeeded = Signal() 
    
    OLIVER_ADMIN_URL = "https://librarya.bne.catholic.edu.au/oliver/welcome.do?_open=1"
    BCE_LOGIN_URL = "https://login.bne.catholic.edu.au/"
    BCE_2FA_URL = "https://primary.bne.catholic.edu.au/my.policy"
    BCE_REDIRECT_URL = "https://federation2.bne.catholic.edu.au/"
    
    def __init__(self):
        super().__init__(self.OLIVER_ADMIN_URL, "Login")
        self.return_to_default_page.hide()
        self.browser.loadFinished.connect(self.on_page_loaded)

    def on_page_loaded(self, ok):
        url = self.browser.url().toString()
        print(url)
        if url == self.OLIVER_ADMIN_URL:
            self.exists(self.BY_NAME, "corporationAlias", self.check_login_status)
        elif url == self.BCE_LOGIN_URL:
            print("loaded bce login") 
            self.click(self.BY_XPATH, '//*[@id="logonForm"]/div[1]/div[1]/a', lambda ok: print(f"BCE clicked: {ok}"))
        elif self.BCE_2FA_URL in url:
            print("loaded bce 2fa or wrong password")
        elif self.BCE_REDIRECT_URL in url:
            print("redirecting")
        else:
            print("error, returning to login")
            self.browser.setUrl(QUrl(self.OLIVER_ADMIN_URL))
    
    def check_login_status(self, result):
        logged_in = not result
        if not logged_in:
            print("loaded oliver corporation selection")
            self.select_scbo()
        elif logged_in:
            print("loaded oliver admin page")
            print("login successful")
            self.login_succeeded.emit()
    
    def select_scbo(self):
        self.select_by_value(self.BY_NAME, "corporationAlias", "SCBO", self.go_to_login) 
        
    def go_to_login(self, ok):
        print(f"SCBO selected: {ok}")
        self.click(self.BY_XPATH, "/html/body/div/div/div/form/span/button", lambda ok: print(f"GO clicked: {ok}"))