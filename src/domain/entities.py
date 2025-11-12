from dataclasses import dataclass
from datetime import datetime
from typing import Optional


class Entity:
    """Base class for all domain entities"""
    def __init__(self, id: Optional[int] = None):
        self.id = id


@dataclass
class Item:
    """Domain entity representing an inventory item"""
    id: Optional[int] = None
    name: str = ""
    description: str = ""
    quantity: int = 0
    price: float = 0.0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def __post_init__(self):
        """Initialize timestamps if not provided"""
        now = datetime.utcnow()
        if self.created_at is None:
            self.created_at = now
        if self.updated_at is None:
            self.updated_at = now

    def update(self, **kwargs):
        """Update item attributes and set updated_at timestamp"""
        for key, value in kwargs.items():
            if hasattr(self, key) and key != 'id':
                setattr(self, key, value)
        self.updated_at = datetime.utcnow()
        return self
