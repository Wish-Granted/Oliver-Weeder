from PySide6.QtWidgets import QDialog, QLineEdit, QTableWidget, QTableWidgetItem, QAbstractItemView, QHeaderView, QLabel, QVBoxLayout, QHBoxLayout
from PySide6.QtGui import QColor, QPixmap
from PySide6.QtCore import Qt

from datetime import datetime

from WidgetConstructor import construct_button

from WeededItemRepository import WeededItemRepository

from MessagePopup import ask

from BrowserProfile import image_dir

class DateItem(QTableWidgetItem):
    # used for displaying date but sorting correctly using ISO string
    def __lt__(self, other):
        a = self.data(Qt.ItemDataRole.UserRole) or ""
        b = other.data(Qt.ItemDataRole.UserRole) or ""
        return a < b

class WeededItemsDialog(QDialog):
    HEADERS = ["Image", "Barcode", "Title", "Borrower", "Date Loaned", "Date Due", "Date Weeded"]
    HIGHLIGHT = QColor(255, 235, 130)

    def __init__(self, parent, weeded_items_repository: WeededItemRepository):
        super().__init__(parent)
        self.weeded_items_repository = weeded_items_repository

        self.setWindowTitle("Weeded Items")
        self.resize(750, 400)

        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("Search all columns...")
        self.search_box.setClearButtonEnabled(True)
        self.search_box.textChanged.connect(self.filter_table)

        self.refresh = construct_button("⟳", lambda: self.load_data(weeded_items_repository.get_all_weeded_items()), "Refresh data")

        self.toolbar = QHBoxLayout()
        self.toolbar.addWidget(self.search_box)
        self.toolbar.addWidget(self.refresh)
        
        self.table = QTableWidget(0, len(self.HEADERS))
        self.table.setHorizontalHeaderLabels(self.HEADERS)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        
        self.status = QLabel()
        self.clear_history = construct_button("Clear history", self.confirm_clear, "Clear weeded item history")
        
        self.footer = QHBoxLayout()
        self.footer.addWidget(self.status)
        self.footer.addStretch(1)
        self.footer.addWidget(self.clear_history)

        layout = QVBoxLayout(self)
        layout.addLayout(self.toolbar)
        layout.addWidget(self.table)
        layout.addLayout(self.footer)

        self.load_data(weeded_items_repository.get_all_weeded_items())
        
    def load_data(self, rows):
        # disable sorting off while inserting
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(rows))

        keys = ["image", "barcode", "title", "borrower", "date_loaned", "date_due", "date_weeded"]

        for r, row in enumerate(rows):
            for c, key in enumerate(keys):
                value = row.get(key)
                if key == "image":
                    item = QTableWidgetItem()
                    pixmap = QPixmap(str(image_dir() / row.get("title"))).scaled(100, 100, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                    item.setData(Qt.ItemDataRole.DecorationRole, pixmap)
                    self.table.setItem(r, c, item)
                    self.table.setRowHeight(r, 100)
                    continue
                elif "date" in key:
                    item = DateItem()
                    if value:
                        item.setData(Qt.ItemDataRole.UserRole, value)
                        value = datetime.fromisoformat(value).strftime("%d/%m/%Y %H:%M:%S")
                else:
                    item = QTableWidgetItem()
                    
                item.setData(Qt.ItemDataRole.DisplayRole, "" if value is None else value)
                self.table.setItem(r, c, item)

        self.table.setSortingEnabled(True)
        self.table.sortItems(6, Qt.SortOrder.DescendingOrder)
        self.filter_table("")

    def filter_table(self, text):
        # each word must appear in row
        terms = text.lower().split()
        visible = 0

        for row in range(self.table.rowCount()):
            cells = [self.table.item(row, col) for col in range(self.table.columnCount())]
            cell_texts = [cell.text().lower() if cell else "" for cell in cells]

            match = all(any(term in cell_text for cell_text in cell_texts) for term in terms)
            self.table.setRowHidden(row, not match)
            if match:
                visible += 1

            # highlight cells
            for cell, cell_text in zip(cells, cell_texts):
                if cell is None:
                    continue
                if terms and any(term in cell_text for term in terms):
                    cell.setBackground(self.HIGHLIGHT)
                    cell.setForeground(Qt.GlobalColor.black)
                else:
                    cell.setData(Qt.ItemDataRole.BackgroundRole, None)
                    cell.setData(Qt.ItemDataRole.ForegroundRole, None)

        self.status.setText(f"Showing {visible} of {self.table.rowCount()} rows")
        
    def confirm_clear(self):
        if ask(self, "Clear history", "Delete all weeded item history?"):
            self.weeded_items_repository.clear_weeded_items()
            self.load_data([])