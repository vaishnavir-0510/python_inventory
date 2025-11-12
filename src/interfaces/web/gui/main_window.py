import sys
from typing import Optional, List

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem, QLineEdit,
    QLabel, QMessageBox, QDialog, QDialogButtonBox, QFormLayout,
    QHeaderView, QFileDialog
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QIcon

from ....domain.entities import Item
from ....domain.interfaces.services import IItemService


class AddEditDialog(QDialog):
    """Dialog for adding or editing inventory items"""
    
    def __init__(self, parent=None, item: Item = None):
        """Initialize the dialog"""
        super().__init__(parent)
        self.item = item
        self.setWindowTitle("Add New Item" if not item else "Edit Item")
        self.setup_ui()
    
    def setup_ui(self):
        """Set up the user interface"""
        layout = QVBoxLayout(self)
        form_layout = QFormLayout()
        
        # Name field
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Enter item name")
        form_layout.addRow("Name*:", self.name_edit)
        
        # Quantity field
        self.quantity_edit = QLineEdit()
        self.quantity_edit.setPlaceholderText("Enter quantity")
        form_layout.addRow("Quantity*:", self.quantity_edit)
        
        # Price field
        self.price_edit = QLineEdit()
        self.price_edit.setPlaceholderText("Enter price")
        form_layout.addRow("Price*:", self.price_edit)
        
        # Buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.validate)
        button_box.rejected.connect(self.reject)
        
        # Populate fields if editing
        if self.item:
            self.name_edit.setText(self.item.name)
            self.quantity_edit.setText(str(self.item.quantity))
            self.price_edit.setText(str(self.item.price))
        
        layout.addLayout(form_layout)
        layout.addWidget(button_box)
    
    def validate(self):
        """Validate the form inputs"""
        name = self.name_edit.text().strip()
        quantity = self.quantity_edit.text().strip()
        price = self.price_edit.text().strip()
        
        if not name:
            QMessageBox.warning(self, "Validation Error", "Name cannot be empty!")
            return
            
        try:
            quantity = int(quantity)
            if quantity < 0:
                raise ValueError("Quantity cannot be negative")
        except ValueError:
            QMessageBox.warning(self, "Validation Error", "Quantity must be a positive integer!")
            return
            
        try:
            price = float(price)
            if price < 0:
                raise ValueError("Price cannot be negative")
        except ValueError:
            QMessageBox.warning(self, "Validation Error", "Price must be a valid number!")
            return
            
        self.accept()
    
    def get_data(self) -> tuple:
        """Get the form data"""
        return (
            self.name_edit.text().strip(),
            int(self.quantity_edit.text().strip()),
            float(self.price_edit.text().strip())
        )


class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self, item_service: IItemService):
        """Initialize the main window"""
        super().__init__()
        self.item_service = item_service
        self.setWindowTitle("Inventory Management System")
        self.setMinimumSize(800, 600)
        self.setup_ui()
        self.load_data()
    
    def setup_ui(self):
        """Set up the user interface"""
        # Main widget and layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout(main_widget)
        
        # Search bar
        search_layout = QHBoxLayout()
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Search items...")
        self.search_edit.textChanged.connect(self.search_items)
        search_layout.addWidget(self.search_edit)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.add_button = QPushButton("Add Item")
        self.add_button.clicked.connect(self.add_item)
        button_layout.addWidget(self.add_button)
        
        self.edit_button = QPushButton("Edit Item")
        self.edit_button.clicked.connect(self.edit_item)
        button_layout.addWidget(self.edit_button)
        
        self.delete_button = QPushButton("Delete Item")
        self.delete_button.clicked.connect(self.delete_item)
        button_layout.addWidget(self.delete_button)
        
        self.export_button = QPushButton("Export to CSV")
        self.export_button.clicked.connect(self.export_to_csv)
        button_layout.addWidget(self.export_button)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Quantity", "Price"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        
        # Add widgets to layout
        layout.addLayout(search_layout)
        layout.addLayout(button_layout)
        layout.addWidget(self.table)
        
        # Apply styles
        self.apply_styles()
    
    def apply_styles(self):
        """Apply styles to the UI elements"""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QTableWidget {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
            QHeaderView::section {
                background-color: #f0f0f0;
                padding: 8px;
                border: none;
                border-right: 1px solid #ddd;
                border-bottom: 1px solid #ddd;
                font-weight: bold;
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                margin: 2px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
            QLineEdit {
                padding: 8px;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
        """)
    
    def load_data(self, search_query: str = None):
        """Load items from the service"""
        try:
            items = self.item_service.list_items(search_query)
            self.table.setRowCount(0)
            
            for row_number, item in enumerate(items):
                self.table.insertRow(row_number)
                self.table.setItem(row_number, 0, QTableWidgetItem(str(item.id)))
                self.table.setItem(row_number, 1, QTableWidgetItem(item.name))
                self.table.setItem(row_number, 2, QTableWidgetItem(str(item.quantity)))
                self.table.setItem(row_number, 3, QTableWidgetItem(f"${item.price:.2f}"))
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load items: {str(e)}")
    
    def add_item(self):
        """Show add item dialog"""
        dialog = AddEditDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            try:
                name, quantity, price = dialog.get_data()
                self.item_service.create_item(name, quantity, price)
                self.load_data()
                QMessageBox.information(self, "Success", "Item added successfully!")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to add item: {str(e)}")
    
    def edit_item(self):
        """Show edit item dialog"""
        selected = self.table.currentRow()
        if selected == -1:
            QMessageBox.warning(self, "No Selection", "Please select an item to edit.")
            return
            
        item_id = int(self.table.item(selected, 0).text())
        try:
            item = self.item_service.get_item(item_id)
            if not item:
                QMessageBox.warning(self, "Not Found", "Item not found.")
                return
                
            dialog = AddEditDialog(self, item)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                name, quantity, price = dialog.get_data()
                updated_item = self.item_service.update_item(
                    item_id, 
                    name=name, 
                    quantity=quantity, 
                    price=price
                )
                if updated_item:
                    self.load_data()
                    QMessageBox.information(self, "Success", "Item updated successfully!")
                else:
                    QMessageBox.warning(self, "Error", "Failed to update item.")
                    
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to edit item: {str(e)}")
    
    def delete_item(self):
        """Delete selected item"""
        selected = self.table.currentRow()
        if selected == -1:
            QMessageBox.warning(self, "No Selection", "Please select an item to delete.")
            return
            
        item_id = int(self.table.item(selected, 0).text())
        item_name = self.table.item(selected, 1).text()
        
        reply = QMessageBox.question(
            self, 
            'Delete Item',
            f'Are you sure you want to delete "{item_name}"?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                if self.item_service.delete_item(item_id):
                    self.load_data()
                    QMessageBox.information(self, "Success", "Item deleted successfully!")
                else:
                    QMessageBox.warning(self, "Error", "Failed to delete item.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete item: {str(e)}")
    
    def search_items(self):
        """Search for items"""
        search_query = self.search_edit.text().strip()
        self.load_data(search_query if search_query else None)
    
    def export_to_csv(self):
        """Export items to CSV file"""
        try:
            file_name, _ = QFileDialog.getSaveFileName(
                self,
                "Export to CSV",
                "",
                "CSV Files (*.csv);;All Files (*)"
            )
            
            if not file_name:
                return
                
            if not file_name.endswith('.csv'):
                file_name += '.csv'
            
            with open(file_name, 'w') as f:
                # Write headers
                headers = []
                for col in range(self.table.columnCount()):
                    headers.append(self.table.horizontalHeaderItem(col).text())
                f.write(','.join(headers) + '\n')
                
                # Write data
                for row in range(self.table.rowCount()):
                    row_data = []
                    for col in range(self.table.columnCount()):
                        item = self.table.item(row, col)
                        if item is not None:
                            # Escape any commas in the data
                            row_data.append(f'"{item.text().replace("\"", "\"\"")}"')
                        else:
                            row_data.append('')
                    f.write(','.join(row_data) + '\n')
                
                QMessageBox.information(self, "Export Successful", f"Data exported to {file_name}")
                
        except Exception as e:
            QMessageBox.critical(self, "Export Failed", f"Failed to export data: {str(e)}")
