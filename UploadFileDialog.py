import csv

from PySide6.QtWidgets import QDialog, QLineEdit, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QSizePolicy, QTableWidget, QAbstractItemView, QHeaderView, QTableWidgetItem, QFileDialog
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QBrush

from WidgetConstructor import construct_button

from MessagePopup import show_error, show_info

class UploadFileDialog(QDialog):    
    TXT_PROMPT = "Input barcode separator"
    CSV_PROMPT = "Select header of barcode column"
    HIGHLIGHT = QColor(255, 235, 130)
    
    def __init__(self, parent, file_path):
        super().__init__(parent)
        self._parent = parent
        
        self.file_type = None
        self.data = None
        self.headers = None
        self.selected_header_index = None
        self.separator = None
        
        self.file_path = file_path
        self.file_type = self.file_path[-3:].lower()
        
        self.setWindowTitle("Upload File")
        self.resize(750, 600)
        
        self.formatting_prompt = QLabel()
        prompt_font = self.formatting_prompt.font()
        prompt_font.setPointSize(prompt_font.pointSize()+4)
        self.formatting_prompt.setFont(prompt_font)
        
        self.separator_input = QLineEdit()
        self.separator_input.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.separator_input.setPlaceholderText("\\n")
        self.separator_input.textEdited.connect(self.on_separator_changed)
        
        self.header_selection = QComboBox()
        self.header_selection.currentIndexChanged.connect(self.on_header_selected)
        
        self.cancel_weeding = construct_button("Cancel weeding", lambda: setattr(self, "cancelled", True), "Cancel in progress weeding")
        self.weed_barcodes = construct_button("Weed barcodes", self.weed_uploaded_barcodes, "Weed uploaded barcodes")
        self.upload_new_file = construct_button("Upload another file", self.upload_another_file, "Upload another file to weed")
        
        self.table = QTableWidget(0, 0)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().sectionClicked.connect(self.on_header_selected)
        self.table.setSortingEnabled(False)
        
        self.formatting = QVBoxLayout()
        self.formatting.addWidget(self.formatting_prompt, alignment=Qt.AlignmentFlag.AlignLeft)
        self.formatting.addWidget(self.separator_input, alignment=Qt.AlignmentFlag.AlignLeft)
        self.formatting.addWidget(self.header_selection, alignment=Qt.AlignmentFlag.AlignLeft)
        
        self.confirmation = QVBoxLayout()
        self.confirmation.addWidget(self.cancel_weeding, alignment=Qt.AlignmentFlag.AlignRight)
        self.confirmation.addWidget(self.weed_barcodes, alignment=Qt.AlignmentFlag.AlignRight)
        self.confirmation.addWidget(self.upload_new_file, alignment=Qt.AlignmentFlag.AlignRight)
        
        self.toolbar = QHBoxLayout()
        self.toolbar.addLayout(self.formatting)
        self.toolbar.addLayout(self.confirmation)
        
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addLayout(self.toolbar)
        self.main_layout.addWidget(self.table)
        self.update_mode()
        
        if self.file_type == "txt":
            self.load_txt()
        elif self.file_type == "csv":
            self.load_csv()
    
    def update_mode(self):
        is_txt = self.file_type == "txt"
        self.formatting_prompt.setText(self.TXT_PROMPT if is_txt else self.CSV_PROMPT)
        self.separator_input.setVisible(is_txt)
        self.header_selection.setVisible(not is_txt)
        self.cancel_weeding.setVisible(False)
    
    def on_separator_changed(self, text):
        self.table.clear()
        if not self.data:
            show_error(self, "No file loaded")
        if not text:
            text = "\n"
        text = (text.replace("\\t", "\t").replace("\\n", "\n").replace("\\r", "\r"))
        self.separator = text
        self.txt_parts = self.data.split(text)
        parts = self.txt_parts
        number_of_columns = 5
        number_of_rows = (len(parts) + number_of_columns - 1) // number_of_columns

        self.table.setColumnCount(number_of_columns)
        self.table.setRowCount(number_of_rows)
        
        for index, barcode in enumerate(parts):
            item = QTableWidgetItem(barcode or "")
            self.table.setItem(index//number_of_columns, index%number_of_columns, item)
        
    def on_header_selected(self, header_index):
        if header_index < 0:
            return
        self.selected_header_index = header_index
        
        self.header_selection.blockSignals(True)
        self.header_selection.setCurrentIndex(header_index)
        self.header_selection.blockSignals(False)
        
        for row in range(self.table.rowCount()):
            for col in range(self.table.columnCount()):
                cell = self.table.item(row, col)
                if cell is None:
                    cell = QTableWidgetItem("")
                    self.table.setItem(row, col, cell)

                if col == header_index:
                    cell.setBackground(self.HIGHLIGHT)
                    cell.setForeground(Qt.GlobalColor.black)
                else:
                    cell.setBackground(QBrush())
                    cell.setForeground(QBrush())
    
    def load_csv(self):
        self.update_mode()
        self.table.clear()
        self.table.setRowCount(0)
        self.table.setColumnCount(0)
        self.table.horizontalHeader().setVisible(True)
        with open(self.file_path, mode="r", newline="", encoding="utf-8-sig") as file:
            reader = csv.reader(file)
            self.rows = list(reader)
        
        if not self.rows:
            show_error(self, "That file is empty")
            return
        
        self.headers = self.rows.pop(0)
        self.table.setColumnCount(len(self.headers))
        self.table.setHorizontalHeaderLabels(self.headers)
        self.table.setRowCount(len(self.rows))
        self.header_selection.blockSignals(True)
        self.header_selection.clear()
        self.header_selection.addItems(self.headers)
        self.header_selection.blockSignals(False)
        self.selected_header_index = 0
        
        for r, row in enumerate(self.rows):
            for c in range(len(self.headers)):
                value = row[c] if c < len(row) else ""
                item = QTableWidgetItem(value)
                self.table.setItem(r, c, item)
                
        self.on_header_selected(0)
            
    def load_txt(self):
        self.update_mode()
        self.table.clear()
        self.table.setRowCount(0)
        self.table.setColumnCount(0)
        with open(self.file_path, "r", encoding="utf-8") as file:
            self.data = file.read().strip()
        if not self.data:
            show_error(self, "That file is empty")
            return
            
        self.table.horizontalHeader().setVisible(False)
        
        self.separator_input.setText("")
        self.on_separator_changed("\n")

    def upload_another_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select a file that contains oliver numbers", "", "Text and CSV Files (*.txt *.csv)")
        
        if not file_path:
            return
        self.file_path = file_path
        self.file_type = file_path[-3:].lower()
        
        if self.file_type == "txt":
            self.load_txt()
        elif self.file_type == "csv":
            self.load_csv()
        else:
            show_error(self, "Invalid file type")
    
    def build_targets(self):
        targets = []
        if self.file_type == "txt":
            number_of_columns = self.table.columnCount()
            for index, raw_barcode in enumerate(self.txt_parts):
                barcode = raw_barcode.strip()
                if barcode:
                    targets.append((barcode, index // number_of_columns, index % number_of_columns))
        elif self.file_type == "csv":
            for r, row in enumerate(self.rows):
                if self.selected_header_index < len(row) and row[self.selected_header_index].strip():
                    targets.append((row[self.selected_header_index].strip(), r, self.selected_header_index))
        return targets
    
    def set_controls_enabled(self, enabled):
        for widget in (self.upload_new_file, self.separator_input, self.header_selection, self.table.horizontalHeader()):
            widget.setEnabled(enabled)
    
    def weed_uploaded_barcodes(self):
        for row in range(self.table.rowCount()):
            for col in range(self.table.columnCount()):
                if cell := self.table.item(row, col):
                    cell.setData(Qt.ItemDataRole.BackgroundRole, None)
                    cell.setData(Qt.ItemDataRole.ForegroundRole, None)
        self.targets = self.build_targets()
        if not self.targets:
            show_error(self, "No barcodes found")
            return
        self.failed = []
        self.cancelled = False
        self.current_cell = None
        self.set_controls_enabled(False)
        self.weed_barcodes.setVisible(False)
        self.cancel_weeding.setVisible(True)
        self.weed_next(0)

    def weed_next(self, index, previous_failed=False):
        if self.current_cell and previous_failed:
            self.current_cell.setBackground(Qt.GlobalColor.red)
            self.current_cell.setForeground(Qt.GlobalColor.black)
        
        if self.cancelled or index >= len(self.targets):
            self.set_controls_enabled(True)
            self.weed_barcodes.setVisible(True)
            self.cancel_weeding.setVisible(False)
            msg = f"Weeded {index - len(self.failed)} items"
            if self.failed:
                msg += f"\nFailed: {len(self.failed)} (in red)"
                show_error(self, msg)
                return
            show_info(self, "Success", msg)
            return
        
        if self.current_cell:
            self.current_cell.setBackground(QBrush())
            self.current_cell.setForeground(QBrush())

        barcode, r, c = self.targets[index]
        self.current_cell = self.table.item(r, c)
        self.current_cell.setBackground(self.HIGHLIGHT)
        self.current_cell.setForeground(Qt.GlobalColor.black)

        def done(results):
            previous_failed = False
            if results is None:
                self.failed.append(barcode)
                previous_failed = True
            self.weed_next(index + 1, previous_failed)

        self._parent.return_and_weed_item(barcode, done, False)