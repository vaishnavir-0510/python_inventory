import sys
import os
import sqlite3
from datetime import datetime
from contextlib import contextmanager
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                            QPushButton, QTableWidget, QTableWidgetItem, QLineEdit,
                            QLabel, QMessageBox, QDialog, QDialogButtonBox, QFormLayout,
                            QHeaderView, QComboBox, QFileDialog)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QIcon


class DatabaseManager:
    def __init__(self):
        self.db_file = "inventory.db"
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        connection = None
        try:
            connection = sqlite3.connect(self.db_file)
            connection.row_factory = sqlite3.Row
            yield connection
        except sqlite3.Error as error:
            if connection:
                connection.rollback()
            QMessageBox.critical(None, "Database Error", f"Database error: {error}")
            raise
        finally:
            if connection:
                connection.close()
    
    def test_connection(self):
        """Test database connection"""
        try:
            with self.get_connection() as connection:
                cursor = connection.cursor()
                cursor.execute("SELECT sqlite_version()")
                db_version = cursor.fetchone()
                print("✅ SQLite version:", db_version[0])
                return True
        except Exception as error:
            QMessageBox.critical(None, "Database Error", f"Failed to connect to database: {error}")
            return False
    
    def create_tables(self):
        """Create necessary tables for inventory management"""
        try:
            with self.get_connection() as connection:
                cursor = connection.cursor()
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS inventory (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        quantity INTEGER NOT NULL,
                        price REAL NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                connection.commit()
        except sqlite3.Error as error:
            QMessageBox.critical(None, "Database Error", f"Failed to create tables: {error}")
            raise

    def execute_query(self, query, params=None, fetch=False):
        """Execute a query and optionally fetch results"""
        try:
            with self.get_connection() as connection:
                cursor = connection.cursor()
                cursor.execute(query, params or ())
                if fetch:
                    return cursor.fetchall()
                connection.commit()
                return True
        except sqlite3.Error as error:
            QMessageBox.critical(None, "Database Error", f"Query failed: {error}")
            return None


class AddEditDialog(QDialog):
    def __init__(self, parent=None, item=None):
        super().__init__(parent)
        self.item = item
        self.setWindowTitle("Add New Item" if not item else "Edit Item")
        self.setup_ui()

    def setup_ui(self):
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
        
        if self.item:
            self.name_edit.setText(self.item[1])
            self.quantity_edit.setText(str(self.item[2]))
            self.price_edit.setText(str(self.item[3]))
        
        layout.addLayout(form_layout)
        layout.addWidget(button_box)
    
    def validate(self):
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
    
    def get_data(self):
        return (
            self.name_edit.text().strip(),
            int(self.quantity_edit.text().strip()),
            float(self.price_edit.text().strip())
        )


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Inventory Management System")
        self.setMinimumSize(800, 600)
        
        # Initialize database
        self.db = DatabaseManager()
        if not self.db.test_connection():
            sys.exit(1)
        
        self.db.create_tables()
        self.setup_ui()
        self.load_data()
    
    def setup_ui(self):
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
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Quantity", "Price", "Created At"])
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
    
    def load_data(self, search_query=None):
        query = "SELECT id, name, quantity, price, created_at FROM inventory"
        params = []
        
        if search_query:
            query += " WHERE name LIKE ?"
            params.append(f"%{search_query}%")
        
        query += " ORDER BY created_at DESC"
        
        items = self.db.execute_query(query, params, fetch=True)
        
        if items is not None:
            self.table.setRowCount(0)
            
            for row_number, row_data in enumerate(items):
                self.table.insertRow(row_number)
                for column_number, data in enumerate(row_data):
                    if column_number == 4:  # Format date
                        data = datetime.strptime(data, "%Y-%m-%d %H:%M:%S").strftime("%Y-%m-%d %H:%M:%S")
                    elif column_number == 3:  # Format price
                        data = f"${float(data):.2f}"
                    self.table.setItem(
                        row_number, 
                        column_number, 
                        QTableWidgetItem(str(data))
                    )
    
    def add_item(self):
        dialog = AddEditDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            name, quantity, price = dialog.get_data()
            query = """
                INSERT INTO inventory (name, quantity, price)
                VALUES (?, ?, ?)
            """
            if self.db.execute_query(query, (name, quantity, price)):
                self.load_data()
    
    def edit_item(self):
        selected = self.table.currentRow()
        if selected == -1:
            QMessageBox.warning(self, "No Selection", "Please select an item to edit.")
            return
            
        item_id = int(self.table.item(selected, 0).text())
        name = self.table.item(selected, 1).text()
        quantity = self.table.item(selected, 2).text()
        price = self.table.item(selected, 3).text().replace('$', '')
        
        dialog = AddEditDialog(self, (item_id, name, quantity, price))
        if dialog.exec() == QDialog.DialogCode.Accepted:
            name, quantity, price = dialog.get_data()
            query = """
                UPDATE inventory 
                SET name = ?, quantity = ?, price = ?
                WHERE id = ?
            """
            if self.db.execute_query(query, (name, quantity, price, item_id)):
                self.load_data()
    
    def delete_item(self):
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
            query = "DELETE FROM inventory WHERE id = ?"
            if self.db.execute_query(query, (item_id,)):
                self.load_data()
    
    def search_items(self):
        search_query = self.search_edit.text().strip()
        self.load_data(search_query if search_query else None)
    
    def export_to_csv(self):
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
        
        try:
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
                            # Remove any commas from the data to avoid CSV issues
                            row_data.append(f'"{item.text().replace("\"", "\"\"")}"')
                        else:
                            row_data.append('')
                    f.write(','.join(row_data) + '\n')
            
            QMessageBox.information(self, "Export Successful", f"Data exported to {file_name}")
        except Exception as e:
            QMessageBox.critical(self, "Export Failed", f"Failed to export data: {str(e)}")


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # Set application font
    font = QFont()
    font.setFamily("Segoe UI")
    font.setPointSize(10)
    app.setFont(font)
    
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
