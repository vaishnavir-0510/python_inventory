from abc import ABC, abstractmethod
from typing import List, Optional
from ...domain.entities import Item


class IItemService(ABC):
    """Interface for item service implementations"""
    
    @abstractmethod
    def create_item(self, name: str, description: str, quantity: int, price: float) -> Item:
        """Create a new item"""
        pass
    
    @abstractmethod
    def get_item(self, item_id: int) -> Optional[Item]:
        """Get an item by ID"""
        pass
    
    @abstractmethod
    def list_items(self) -> List[Item]:
        """List all items"""
        pass
    
    @abstractmethod
    def update_item(self, item_id: int, **kwargs) -> Optional[Item]:
        """Update an existing item"""
        pass
    
    @abstractmethod
    def delete_item(self, item_id: int) -> bool:
        """Delete an item by ID"""
        pass
    
    @abstractmethod
    def update_inventory(self, item_id: int, quantity_change: int) -> Optional[Item]:
        """Update item inventory level"""
        pass
