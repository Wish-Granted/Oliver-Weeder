from AutomatedWebPanel import AutomatedWebPanel

import logging
from urllib.parse import urlsplit

log = logging.getLogger(__name__)

class CirculationDeskPanel(AutomatedWebPanel):
    return_ready = False
    
    CIRCULATION_DESK_URL = "https://librarya.bne.catholic.edu.au/oliver/circulation/circulationDesk/dialog.do"

    RETURN_MODE_XPATH = '//*[@id="returnButton"]/button'
    SHOW_MORE_XPATH = '//*[@id="borrowerTabPanelContainer"]/table/tbody/tr/td/div/table[2]/tbody/tr/td[2]/table/tbody/tr[4]/td/button'
    BARCODE_INPUT_ID = "circDeskUserText"
    LAST_RETURNED_TITLE_XPATH = '//*[@id="returnsTable"]/tbody/tr[2]/td[2]/div'
    LAST_RETURNED_BARCODE_XPATH = '//*[@id="returnsTable"]/tbody/tr[2]/td[3]/div'
    LAST_RETURNED_IMAGE_SRC_XPATH = '//*[@id="returnsTable"]/tbody/tr[2]/td[1]/img'
    LAST_RETURNED_BORROWER_XPATH = '//*[@id="returnsTable"]/tbody/tr[2]/td[5]/div'
    LAST_RETURNED_DATE_LOANED_XPATH = '//*[@id="returnsTable"]/tbody/tr[2]/td[6]/div'
    LAST_RETURNED_DATE_DUE_XPATH = '//*[@id="returnsTable"]/tbody/tr[2]/td[7]/div'
    ROWS_XPATH = '//*[@id="returnsTable"]/tbody/tr'
    IGNORE_DUPLICATE_WINDOW_WARNING_ID = "dialogButton_Ignore"
    PAGE_HEADER_XPATH = '//*[@id="contentContainer"]/div[1]'
    
    def __init__(self):
        super().__init__(self.CIRCULATION_DESK_URL, "Circulation Desk")
        self.return_ready = False
        self.browser.loadFinished.connect(self.on_page_loaded)

    def set_return_ready(self, ok):
        self.return_ready = ok

    def on_page_loaded(self, ok):
        #add check for duplicate window warning
        self.wait_for(
            self.BY_XPATH, 
            self.RETURN_MODE_XPATH, 
            lambda ok: self.click(
                self.BY_XPATH, 
                self.RETURN_MODE_XPATH, 
                lambda ok: self.set_return_ready(True)
                ) if ok == "done" else self.set_return_ready(False), 
            self.WAIT_FOR_ELEMENT_CLICKABLE
            )
        self.wait_for(
            self.BY_XPATH,
            self.SHOW_MORE_XPATH, 
            lambda ok: self.click(
                self.BY_XPATH, 
                self.SHOW_MORE_XPATH, 
                lambda ok: log.debug(f"Show more rows clicked: {ok}")
                ) if ok == "done" else None, 
            self.WAIT_FOR_ELEMENT_CLICKABLE, 
            poll_ms=25
            ) 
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
        
    def return_item(self, barcode, callback=None):
        self.type_and_enter(self.BY_ID, self.BARCODE_INPUT_ID, f"{barcode}", callback)
        
    def get_last_returned_image_src(self, callback=None):
        self.get_image_src(self.BY_XPATH, self.LAST_RETURNED_IMAGE_SRC_XPATH, callback)

    def get_last_returned_title(self, callback=None):
        self.get_text(self.BY_XPATH, self.LAST_RETURNED_TITLE_XPATH, callback)

    def get_last_returned_barcode(self, callback=None):
        self.get_text(self.BY_XPATH, self.LAST_RETURNED_BARCODE_XPATH, callback)
        
    def get_last_returned_borrower(self, callback=None):
        self.get_text(self.BY_XPATH, self.LAST_RETURNED_BORROWER_XPATH, callback)

    def get_last_returned_date_loaned(self, callback=None):
        self.get_text(self.BY_XPATH, self.LAST_RETURNED_DATE_LOANED_XPATH, callback)

    def get_last_returned_date_due(self, callback=None):
        self.get_text(self.BY_XPATH, self.LAST_RETURNED_DATE_DUE_XPATH, callback)
    
    def get_last_returned_information(self, callback):
        results = {}

        def get_date_due(date_due):
            results["date_due"] = date_due
            callback(results)

        def get_date_loaned(date_loaned):
            results["date_loaned"] = date_loaned
            self.get_last_returned_date_due(get_date_due)

        def get_borrower(borrower):
            results["borrower"] = borrower
            self.get_last_returned_date_loaned(get_date_loaned)

        def get_barcode(barcode):
            results["barcode"] = barcode
            self.get_last_returned_borrower(get_borrower)

        def get_title(title):
            results["title"] = title
            self.get_last_returned_barcode(get_barcode)

        def get_image(src):
            results["image_src"] = src
            self.get_last_returned_title(get_title)

        self.get_last_returned_image_src(get_image)

    def return_item_and_get_info(self, barcode, callback, timeout_ms=10000):
        def after_count(before):
            def on_row_added(status):
                if status != 'done':
                    callback(None)
                    return
                def after_hover(ok):
                    self.wait_for(
                        self.BY_XPATH, self.LAST_RETURNED_IMAGE_SRC_XPATH,
                        lambda s: self.get_last_returned_information(callback),
                        self.WAIT_FOR_IMAGE_READY, timeout_ms=500,
                    )

                self.hover(self.BY_XPATH, self.LAST_RETURNED_IMAGE_SRC_XPATH, after_hover)

            # wait for the row count to exceed the old one
            self.return_item(barcode, lambda ok: self.wait_for(self.BY_XPATH, self.ROWS_XPATH, on_row_added, self.WAIT_FOR_COUNT_ABOVE, timeout_ms, extra=before))

        self.count(self.BY_XPATH, self.ROWS_XPATH, after_count)