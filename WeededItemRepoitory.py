from abc import ABC

class WeededItemRepository(ABC):
    def get_last_weeded_item():
        """Returns the last weeded item"""
        raise NotImplementedError

    def get_all_weeded_items():
        """Returns all weeded items"""
        raise NotImplementedError

    def clear_weeded_items():
        """Clears the weeded items"""
        raise NotImplementedError