from PySide6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QDialog, QLineEdit, QCheckBox, QFileDialog, QApplication
from PySide6.QtCore import Qt, QUrl, QSettings
from PySide6.QtGui import QPixmap

from datetime import datetime

import sys

from OliverLoginPanel import OliverLoginPanel
from CirculationDeskPanel import CirculationDeskPanel
from WeedManagementPanel import WeedManagementPanel

from WidgetConstructor import construct_button

from KeyListener import KeyListener
from EditKeybindDialog import EditKeybindDialog
from AutomatedInputs import get_selected_text

from MessagePopup import show_error

from WeededItemRepository import WeededItemRepository
from WeededItemsDialog import WeededItemsDialog

from BrowserProfile import request_image_download

from UploadFileDialog import UploadFileDialog

from Resources import resource_path

import logging
from urllib.parse import urlsplit

log = logging.getLogger(__name__)

class MainWindow(QMainWindow):
    is_upload_file_dialog_open = False
    
    def __init__(self, weeded_item_repository: WeededItemRepository):
        super().__init__()
        self.weeded_item_repository = weeded_item_repository

        self.setWindowTitle(f"Oliver Weeder v{QApplication.applicationVersion()}")
        self.resize(1024, 768)
        
        self.central_widget = QWidget()
        self.main_vertical_layout = QVBoxLayout(self.central_widget)
        
        self.login_panel = OliverLoginPanel()
        self.login_panel.login_succeeded.connect(self.on_login_succeeded)
        self.main_vertical_layout.addWidget(self.login_panel)
        
        self.setCentralWidget(self.central_widget)
        
    def on_login_succeeded(self):
        self.login_panel.hide()
        
        self.menu_thirds = QHBoxLayout()

        logo = QPixmap(str(resource_path("oliver_weeder_logo.png")))
        column1 = QLabel()
        column1.setPixmap(logo)
        self.menu_thirds.addStretch(1)
        self.menu_thirds.addWidget(column1, 15, Qt.AlignmentFlag.AlignVCenter)

        
        self.column2 = QVBoxLayout()
        self.column2.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.listener = KeyListener()
        self.listener.keybind_pressed.connect(self.weed_selected_text)
        self.listener.start()

        self.weed_selected = QHBoxLayout()
        self.weed_selected_prompt1 = QLabel("Highlight a barcode and press ")
        self.change_weed_selected_keybind = construct_button(f"{self.listener.keybind}", self.change_keybind, "Change keybind")
        self.weed_selected_prompt2 = QLabel(" to return and weed")
        self.weed_selected.addWidget(self.weed_selected_prompt1)
        self.weed_selected.addWidget(self.change_weed_selected_keybind)
        self.weed_selected.addWidget(self.weed_selected_prompt2)
        self.weed_selected.setSpacing(0)

        self.weed_upload = QHBoxLayout()
        self.weed_upload_prompt = QLabel("Weed a bunch of items at once:")
        self.upload_file = construct_button(f"Upload file", self.do_weed_upload, "Upload a file containing barcodes for weeding")
        self.weed_upload.addWidget(self.weed_upload_prompt)
        self.weed_upload.addWidget(self.upload_file)

        self.manual_barcode_input = QHBoxLayout()
        self.barcode_input = QLineEdit()
        self.barcode_input.setPlaceholderText("Enter a barcode manually")
        self.confirm_manual_weed = construct_button("Enter", lambda: self.return_and_weed_item(self.barcode_input.text()), "Return and weed inputted barcode")
        self.manual_barcode_input.addWidget(self.barcode_input)
        self.manual_barcode_input.addWidget(self.confirm_manual_weed)
        
        self.always_on_top = QCheckBox("Always on top")
        self.always_on_top.checkStateChanged.connect(self.set_always_on_top)

        self.column2.addStretch(2)
        self.column2.addLayout(self.weed_selected, 1)
        self.column2.setAlignment(self.weed_selected, Qt.AlignmentFlag.AlignHCenter)
        self.column2.addStretch(1)
        self.column2.addLayout(self.weed_upload, 1)
        self.column2.setAlignment(self.weed_upload, Qt.AlignmentFlag.AlignHCenter)
        self.column2.addStretch(1)
        self.column2.addLayout(self.manual_barcode_input, 1)
        self.column2.setAlignment(self.manual_barcode_input, Qt.AlignmentFlag.AlignHCenter)
        self.column2.addStretch(1)
        self.column2.addWidget(self.always_on_top, 1)
        self.column2.setAlignment(self.always_on_top, Qt.AlignmentFlag.AlignHCenter)
        self.column2.addStretch(2)
        
        self.menu_thirds.addLayout(self.column2, 15)
        
        self.column3 = QHBoxLayout()
        self.column3.addStretch(1)
        
        self.last_returned_image_placeholder = QPixmap(str(resource_path("resource_image_placeholder.png")))
        self.last_returned_image = QLabel()
        self.last_returned_image.setPixmap(self.last_returned_image_placeholder)
        self.last_returned_image.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.last_returned_image.setFixedSize(150, 150)
        
        self.column3.addWidget(self.last_returned_image)
        
        self.last_returned_item_info = QVBoxLayout()
        self.last_returned_item_info.setAlignment(Qt.AlignmentFlag.AlignVCenter)

        self.last_returned_prompt = QLabel("Last returned item:")
        new_font = self.last_returned_prompt.font()
        new_font.setPointSize(new_font.pointSize()+2)
        self.last_returned_prompt.setFont(new_font)
        self.last_returned_barcode_prompt = QLabel("Barcode:")
        self.last_returned_barcode = QLabel("...")
        self.last_returned_title_prompt = QLabel("Title:")
        self.last_returned_title = QLabel("...")
        self.last_returned_borrower_prompt = QLabel("Borrower:")
        self.last_returned_borrower = QLabel("...")
        self.view_all_weeded_items = construct_button("View all weeded items", self.do_view_all_weeded_items, "View all previously weeded items in a new window")

        self.last_returned_item_info.addStretch(2)
        self.last_returned_item_info.addWidget(self.last_returned_prompt)
        self.last_returned_item_info.setAlignment(self.last_returned_prompt, Qt.AlignmentFlag.AlignRight)
        self.last_returned_item_info.addStretch(1)
        self.last_returned_item_info.addWidget(self.last_returned_barcode_prompt)
        self.last_returned_item_info.setAlignment(self.last_returned_barcode_prompt, Qt.AlignmentFlag.AlignRight)
        self.last_returned_item_info.addWidget(self.last_returned_barcode)
        self.last_returned_item_info.setAlignment(self.last_returned_barcode, Qt.AlignmentFlag.AlignRight)
        self.last_returned_item_info.addStretch(1)
        self.last_returned_item_info.addWidget(self.last_returned_title_prompt)
        self.last_returned_item_info.setAlignment(self.last_returned_title_prompt, Qt.AlignmentFlag.AlignRight)
        self.last_returned_item_info.addWidget(self.last_returned_title)
        self.last_returned_item_info.setAlignment(self.last_returned_title, Qt.AlignmentFlag.AlignRight)
        self.last_returned_item_info.addStretch(1)
        self.last_returned_item_info.addWidget(self.last_returned_borrower_prompt)
        self.last_returned_item_info.setAlignment(self.last_returned_borrower_prompt, Qt.AlignmentFlag.AlignRight)
        self.last_returned_item_info.addWidget(self.last_returned_borrower)
        self.last_returned_item_info.setAlignment(self.last_returned_borrower, Qt.AlignmentFlag.AlignRight)
        self.last_returned_item_info.addStretch(2)
        self.last_returned_item_info.addWidget(self.view_all_weeded_items)
        self.last_returned_item_info.setAlignment(self.view_all_weeded_items, Qt.AlignmentFlag.AlignRight)
        self.last_returned_item_info.addStretch(2)
        
        self.column3.addLayout(self.last_returned_item_info)

        self.menu_thirds.addLayout(self.column3, 15)
        self.menu_thirds.addStretch(1)
        
        self.main_vertical_layout.addLayout(self.menu_thirds, 1)
        
        self.web_panels = QHBoxLayout()
        
        self.circulation_desk = CirculationDeskPanel()
        self.weed_management = WeedManagementPanel()
        self.web_panels.addWidget(self.circulation_desk)
        self.web_panels.addWidget(self.weed_management)
        
        self.main_vertical_layout.addLayout(self.web_panels, 2)
    
    def change_keybind(self):
        self.listener.changing_keybind = True
        dialog = EditKeybindDialog(self, self.listener.keybind)
        
        self.listener.key_pressed.connect(dialog.change_last_keystroke)
        
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.listener.keybind = dialog.last_keystroke
            QSettings().setValue("keybind", self.listener.keybind)
            self.change_weed_selected_keybind.setText(self.listener.keybind)
        
        self.listener.key_pressed.disconnect(dialog.change_last_keystroke)
        self.listener.changing_keybind = False

    def weed_selected_text(self):
        if not self.circulation_desk.return_ready or not self.weed_management.weeding_ready:
            show_error(self, "Please wait for the oliver pages to load")
            return
        barcode = get_selected_text().strip()
        if not barcode:
            show_error(self, "Selected text is empty")
            return
        if barcode == "timeout":
            show_error(self, "Failed to get clipboard")
            return
        self.return_and_weed_item(barcode)

    def return_and_weed_item(self, barcode, callback=None, show_errors=True):
        item_information = {}
        if not self.circulation_desk.return_ready or not self.weed_management.weeding_ready:
            if show_errors:
                show_error(self, "Please wait for the oliver pages to load")
            if callback:
                callback(None)
            return

        def return_item():
            self.circulation_desk.return_item_and_get_info(barcode, lambda results: weed_item(results))

        def weed_item(results, second_try = False):
            nonlocal item_information
            if results is None:
                if show_errors:
                    show_error(self, "Oliver didn't respond for this item")
                if callback:
                    callback(None)
                return
            if not results["image_src"]:
                item_information = results
                if second_try:
                    if show_errors:
                        show_error(self, "Item does not exist")
                    if callback:
                        callback(None)
                    return
                self.circulation_desk.return_item_and_get_info(barcode, lambda results: weed_item(results, second_try=True))
                return
            if not second_try:
                item_information = results
            elif second_try:
                item_information["image_src"] = results["image_src"]
            self.weed_management.append_weed_input_text(barcode, lambda ok: log_item_details(item_information))

        def log_item_details(results):
            self.last_returned_barcode.setText(results["barcode"])
            self.last_returned_title.setText(results["title"])
            self.last_returned_borrower.setText(results["borrower"] if results["borrower"] != " " else "None")

            self.weeded_item_repository.add_weeded_item(
                barcode = results["barcode"],
                title = results["title"],
                borrower = results["borrower"] if results["borrower"].strip() else None,
                date_loaned = datetime.strptime(results["date_loaned"], "%d/%m/%Y").date().isoformat() if results["date_loaned"].strip() else None,
                date_due = datetime.strptime(results["date_due"], "%d/%m/%Y").date().isoformat() if results["date_due"].strip() else None,
                date_weeded = datetime.now().isoformat(),
                image_src = results["image_src"]
            )

            def on_image_saved(path):
                if path is None:
                    return
                pixmap = QPixmap(str(path))
                self.last_returned_image.setPixmap(pixmap.scaled(self.last_returned_image.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))

            request_image_download(self.circulation_desk.browser, QUrl(results["image_src"]), f"{results['title']}.jpg", on_image_saved)

            callback(results) if callback else None

        return_item()

    def do_weed_upload(self):
        if not self.circulation_desk.return_ready or not self.weed_management.weeding_ready:
            show_error(self, "Please wait for the oliver pages to load")
            return

        if self.is_upload_file_dialog_open:
            self.upload_file_dialog.showNormal()
            self.upload_file_dialog.raise_() 
            return
        
        file_path, _ = QFileDialog.getOpenFileName(self, "Select a file that contains oliver numbers", "", "Text and CSV Files (*.txt *.csv)")
        
        if not file_path:
            return
        if file_path[-3:].lower() not in ("txt", "csv"):
            show_error(self, "Invalid file type")
        
        self.upload_file_dialog = UploadFileDialog(self, file_path)
        self.is_upload_file_dialog_open = True
        self.upload_file_dialog.finished.connect(lambda: setattr(self, "is_upload_file_dialog_open", False))
        self.upload_file_dialog.show()

    def set_always_on_top(self, state):
        on_top = state == Qt.CheckState.Checked

        if sys.platform == "darwin":
            try:
                import objc
                from AppKit import NSFloatingWindowLevel, NSNormalWindowLevel

                view = objc.objc_object(c_void_p=int(self.winId()))
                window = view.window()
                if window is None:
                    raise RuntimeError("NSWindow not available yet")
                window.setLevel_(NSFloatingWindowLevel if on_top else NSNormalWindowLevel)
                return True
            except Exception as e:
                log.debug(f"Native always-on-top failed, using Qt flag: {e}")
        
        # windows/ linux or mac fallback    
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, on_top)
        self.show()

    def do_view_all_weeded_items(self):
        self.weeded_items_dialog = WeededItemsDialog(self, self.weeded_item_repository)

        self.weeded_items_dialog.show()