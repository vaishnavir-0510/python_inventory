from typing import List, Optional
from dataclasses import dataclass
from ...domain.entities import Item
from ...domain.interfaces.repositories import IItemRepository
from ...domain.interfaces.services import IItemService


@dataclass
class ItemUseCases(IItemService):
    """Implementation of item use cases"""
    item_repository: IItemRepository
    
    def get_item(self, item_id: int) -> Optional[Item]:
        """Get an item by ID"""
        return self.item_repository.get_by_id(item_id)
    
    def list_items(self, search: str = None) -> List[Item]:
        """List all items, optionally filtered by search term"""
        return self.item_repository.get_all(search)
    
    def create_item(self, name: str, quantity: int, price: float) -> Item:
        """Create a new item"""
        if not name or not isinstance(name, str):
            raise ValueError("Name is required and must be a string")
        if not isinstance(quantity, int) or quantity < 0:
            raise ValueError("Quantity must be a non-negative integer")
        if not isinstance(price, (int, float)) or price < 0:
            raise ValueError("Price must be a non-negative number")
            
        item = Item(name=name, quantity=quantity, price=price)
        return self.item_repository.add(item)
    
    def update_item(self, item_id: int, **kwargs) -> Optional[Item]:
        """Update an existing item"""
        item = self.item_repository.get_by_id(item_id)
        if not item:
            return None
            
        # Only update provided fields
        for key, value in kwargs.items():
            if hasattr(item, key) and value is not None:
                setattr(item, key, value)
                
        if self.item_repository.update(item):
            return item
        return None
    
    def delete_item(self, item_id: int) -> bool:
        """Delete an item by ID"""
        return self.item_repository.delete(item_id)
