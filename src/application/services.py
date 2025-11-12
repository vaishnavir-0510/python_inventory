from typing import List, Optional
from datetime import datetime
from src.domain.entities import Item
from src.domain.interfaces.services import IItemService
from src.domain.interfaces.repositories import IItemRepository


class ItemService(IItemService):
    """Application service for item management"""
    
    def __init__(self, item_repository: IItemRepository):
        self.item_repository = item_repository
    
    def create_item(self, name: str, description: str, quantity: int, price: float) -> Item:
        """Create a new item with validation"""
        if not name or not isinstance(name, str):
            raise ValueError("Item name is required and must be a string")
        if not isinstance(quantity, int) or quantity < 0:
            raise ValueError("Quantity must be a non-negative integer")
        if not isinstance(price, (int, float)) or price < 0:
            raise ValueError("Price must be a non-negative number")
        
        item = Item(
            name=name,
            description=description or "",
            quantity=quantity,
            price=float(price)
        )
        
        return self.item_repository.create(item)
    
    def get_item(self, item_id: int) -> Optional[Item]:
        """Get an item by ID"""
        if not isinstance(item_id, int) or item_id <= 0:
            raise ValueError("Item ID must be a positive integer")
        return self.item_repository.get_by_id(item_id)
    
    def list_items(self) -> List[Item]:
        """List all items"""
        return self.item_repository.get_all()
    
    def update_item(self, item_id: int, **kwargs) -> Optional[Item]:
        """Update an existing item"""
        item = self.get_item(item_id)
        if not item:
            return None
            
        # Only allow updating specific fields
        allowed_fields = {'name', 'description', 'quantity', 'price'}
        update_data = {k: v for k, v in kwargs.items() if k in allowed_fields}
        
        # Validate quantity and price if they're being updated
        if 'quantity' in update_data and not isinstance(update_data['quantity'], int):
            raise ValueError("Quantity must be an integer")
        if 'price' in update_data and not isinstance(update_data['price'], (int, float)):
            raise ValueError("Price must be a number")
        
        # Apply updates
        item.update(**update_data)
        
        # Save to repository
        if self.item_repository.update(item):
            return item
        return None
    
    def delete_item(self, item_id: int) -> bool:
        """Delete an item by ID"""
        if not isinstance(item_id, int) or item_id <= 0:
            raise ValueError("Item ID must be a positive integer")
        return self.item_repository.delete(item_id)
    
    def update_inventory(self, item_id: int, quantity_change: int) -> Optional[Item]:
        """Update item inventory level"""
        if not isinstance(quantity_change, int):
            raise ValueError("Quantity change must be an integer")
            
        item = self.get_item(item_id)
        if not item:
            return None
            
        new_quantity = item.quantity + quantity_change
        if new_quantity < 0:
            raise ValueError("Insufficient inventory")
            
        item.quantity = new_quantity
        if self.item_repository.update(item):
            return item
        return None
