from typing import List, Optional
from dataclasses import dataclass
from ....domain.entities import Item
from ....domain.interfaces.services import IItemService
from ....domain.interfaces.repositories import IItemRepository
from ..use_cases.item_use_cases import ItemUseCases


@dataclass
class ItemService(IItemService):
    """Service for item operations"""
    item_repository: IItemRepository
    
    def __post_init__(self):
        self.use_cases = ItemUseCases(item_repository=self.item_repository)
    
    def get_item(self, item_id: int) -> Optional[Item]:
        """Get an item by ID"""
        return self.use_cases.get_item(item_id)
    
    def list_items(self, search: str = None) -> List[Item]:
        """List all items, optionally filtered by search term"""
        return self.use_cases.list_items(search)
    
    def create_item(self, name: str, quantity: int, price: float) -> Item:
        """Create a new item"""
        return self.use_cases.create_item(name, quantity, price)
    
    def update_item(self, item_id: int, **kwargs) -> Optional[Item]:
        """Update an existing item"""
        return self.use_cases.update_item(item_id, **kwargs)
    
    def delete_item(self, item_id: int) -> bool:
        """Delete an item by ID"""
        return self.use_cases.delete_item(item_id)
