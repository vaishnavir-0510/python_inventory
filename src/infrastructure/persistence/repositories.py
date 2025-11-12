from typing import List, Optional
from datetime import datetime
from ...domain.entities import Item
from ...domain.interfaces.repositories import IItemRepository

class SQLiteItemRepository(IItemRepository):
    def __init__(self, database):
        self.db = database
        self._create_tables()

    def _create_tables(self):
        """Create the necessary database tables if they don't exist"""
        query = """
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            quantity INTEGER NOT NULL DEFAULT 0,
            price REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        self.db.execute(query)
        self.db.connection.commit()

    def create(self, item: Item) -> Item:
        query = """
        INSERT INTO items (name, description, quantity, price)
        VALUES (?, ?, ?, ?)
        """
        cursor = self.db.connection.cursor()
        cursor.execute(
            query,
            (item.name, item.description, item.quantity, item.price)
        )
        self.db.connection.commit()
        item.id = cursor.lastrowid
        return item

    def get_by_id(self, item_id: int) -> Optional[Item]:
        query = "SELECT * FROM items WHERE id = ?"
        result = self.db.fetch_one(query, (item_id,))
        if result:
            return self._map_to_entity(result)
        return None

    def get_all(self) -> List[Item]:
        query = "SELECT * FROM items ORDER BY name"
        results = self.db.fetch_all(query)
        return [self._map_to_entity(row) for row in results]

    def update(self, item: Item) -> bool:
        query = """
        UPDATE items 
        SET name = ?, description = ?, quantity = ?, price = ?, updated_at = ?
        WHERE id = ?
        """
        cursor = self.db.connection.cursor()
        cursor.execute(
            query,
            (
                item.name,
                item.description,
                item.quantity,
                item.price,
                datetime.utcnow(),
                item.id
            )
        )
        self.db.connection.commit()
        return cursor.rowcount > 0

    def delete(self, item_id: int) -> bool:
        query = "DELETE FROM items WHERE id = ?"
        cursor = self.db.connection.cursor()
        cursor.execute(query, (item_id,))
        self.db.connection.commit()
        return cursor.rowcount > 0

    def _map_to_entity(self, row) -> Item:
        """Map database row to Item entity"""
        return Item(
            id=row['id'],
            name=row['name'],
            description=row['description'],
            quantity=row['quantity'],
            price=row['price'],
            created_at=row['created_at'],
            updated_at=row.get('updated_at')
        )
