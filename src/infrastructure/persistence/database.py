import sqlite3
from contextlib import contextmanager
from typing import Optional, List, Dict, Any, Union


class Database:
    """Database connection manager"""
    
    def __init__(self, db_file: str = "inventory.db"):
        """Initialize database connection"""
        self.db_file = db_file
        self.connection = sqlite3.connect(self.db_file)
        self.connection.row_factory = sqlite3.Row
        self._create_tables()
    
    @property
    def connection(self):
        return self._connection
    
    @connection.setter
    def connection(self, conn):
        self._connection = conn
        self._connection.row_factory = sqlite3.Row
    
    def execute(self, query: str, params: tuple = ()) -> sqlite3.Cursor:
        """Execute a query and return the cursor"""
        cursor = self.connection.cursor()
        cursor.execute(query, params)
        return cursor
    
    def fetch_one(self, query: str, params: tuple = ()) -> Optional[Dict[str, Any]]:
        """Fetch a single row from the database"""
        cursor = self.execute(query, params)
        result = cursor.fetchone()
        if result:
            return dict(result)
        return None
    
    def fetch_all(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """Fetch all rows from the database"""
        cursor = self.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]
    
    def _create_tables(self):
        """Create necessary database tables"""
        cursor = self.connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                quantity INTEGER NOT NULL DEFAULT 0,
                price REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        self.connection.commit()
    
    def close(self):
        """Close the database connection"""
        if hasattr(self, '_connection') and self._connection:
            self._connection.close()
    
    def __del__(self):
        """Ensure connection is closed when object is destroyed"""
        self.close()
    
    @contextmanager
    def transaction(self):
        """Context manager for database transactions"""
        conn = None
        try:
            conn = sqlite3.connect(self.db_file)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            yield cursor
            conn.commit()
        except Exception as e:
            if conn:
                conn.rollback()
            raise e
        finally:
            if conn:
                conn.close()
