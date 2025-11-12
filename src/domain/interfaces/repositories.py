from abc import ABC, abstractmethod
from typing import List, Optional
from ...domain.entities import Item


class IItemRepository(ABC):
    """Interface for item repository"""
    
    @abstractmethod
    def get_by_id(self, item_id: int) -> Optional[Item]:
        """Get item by ID"""
        pass
    
    @abstractmethod
    def get_all(self, search: str = None) -> List[Item]:
        """Get all items, optionally filtered by search term"""
        pass
    
    @abstractmethod
    def add(self, item: Item) -> Item:
        """Add a new item"""
        pass
    
    @abstractmethod
    def update(self, item: Item) -> bool:
        """Update an existing item"""
        pass
    
    @abstractmethod
    def delete(self, item_id: int) -> bool:
        """Delete an item by ID"""
        pass
