from abc import ABC

class WeededItemRepository(ABC):
    def get_weeded_item(self, weed_id):
        raise NotImplementedError

    def add_weeded_item(self, barcode, title, borrower, date_loaned, date_due, date_weeded, image_src):
        raise NotImplementedError

    def get_last_weeded_item(self):
        """Returns the last weeded item"""
        raise NotImplementedError

    def get_all_weeded_items(self):
        """Returns all weeded items"""
        raise NotImplementedError

    def clear_weeded_items(self):
        """Clears the weeded items"""
        raise NotImplementedError