import sys

from PyQt6.QtWidgets import QApplication

from src.infrastructure.persistence.database import Database
from src.infrastructure.persistence.repositories import SQLiteItemRepository
from src.application.services import ItemService
from .main_window import MainWindow


def create_gui_application():
    """Create and configure the GUI application"""
    # Initialize the application
    app = QApplication(sys.argv)
    
    # Set application-wide styles
    app.setStyle('Fusion')
    
    # Set application font
    font = app.font()
    font.setFamily("Segoe UI")
    font.setPointSize(10)
    app.setFont(font)
    
    # Set up dependency injection
    database = Database()
    item_repository = SQLiteItemRepository(database)
    item_service = ItemService(item_repository=item_repository)
    
    # Create and show the main window
    window = MainWindow(item_service=item_service)
    window.show()
    
    return app, window


def run_gui():
    """Run the GUI application"""
    app, _ = create_gui_application()
    sys.exit(app.exec())


if __name__ == "__main__":
    run_gui()
