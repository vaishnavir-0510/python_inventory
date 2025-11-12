from typing import List, Optional
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel

from ....domain.entities import Item
from ....domain.interfaces.services import IItemService


class ItemCreate(BaseModel):
    """Schema for creating a new item"""
    name: str
    quantity: int
    price: float


class ItemUpdate(BaseModel):
    """Schema for updating an existing item"""
    name: Optional[str] = None
    quantity: Optional[int] = None
    price: Optional[float] = None


class ItemResponse(BaseModel):
    """Response schema for item operations"""
    id: int
    name: str
    quantity: int
    price: float
    created_at: str
    
    @classmethod
    def from_entity(cls, item: Item) -> 'ItemResponse':
        """Convert an Item entity to a response model"""
        return cls(
            id=item.id,
            name=item.name,
            quantity=item.quantity,
            price=item.price,
            created_at=item.created_at.isoformat()
        )


class ItemController:
    """Controller for handling item-related HTTP requests"""
    
    def __init__(self, item_service: IItemService):
        self.router = APIRouter(prefix="/items", tags=["items"])
        self.item_service = item_service
        self._setup_routes()
    
    def _setup_routes(self):
        """Set up the API routes"""
        self.router.add_api_route(
            "/", 
            self.list_items, 
            methods=["GET"],
            response_model=List[ItemResponse]
        )
        self.router.add_api_route(
            "/{item_id}", 
            self.get_item, 
            methods=["GET"],
            response_model=ItemResponse
        )
        self.router.add_api_route(
            "/", 
            self.create_item, 
            methods=["POST"],
            status_code=201,
            response_model=ItemResponse
        )
        self.router.add_api_route(
            "/{item_id}", 
            self.update_item, 
            methods=["PUT"],
            response_model=ItemResponse
        )
        self.router.add_api_route(
            "/{item_id}", 
            self.delete_item, 
            methods=["DELETE"],
            status_code=204
        )
    
    async def list_items(self, search: str = None) -> List[ItemResponse]:
        """List all items, optionally filtered by search term"""
        items = self.item_service.list_items(search)
        return [ItemResponse.from_entity(item) for item in items]
    
    async def get_item(self, item_id: int) -> ItemResponse:
        """Get a single item by ID"""
        item = self.item_service.get_item(item_id)
        if not item:
            raise HTTPException(status_code=404, detail="Item not found")
        return ItemResponse.from_entity(item)
    
    async def create_item(self, item_data: ItemCreate) -> ItemResponse:
        """Create a new item"""
        try:
            item = self.item_service.create_item(
                name=item_data.name,
                quantity=item_data.quantity,
                price=item_data.price
            )
            return ItemResponse.from_entity(item)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    async def update_item(
        self, 
        item_id: int, 
        item_data: ItemUpdate
    ) -> ItemResponse:
        """Update an existing item"""
        try:
            update_data = {}
            if item_data.name is not None:
                update_data['name'] = item_data.name
            if item_data.quantity is not None:
                update_data['quantity'] = item_data.quantity
            if item_data.price is not None:
                update_data['price'] = item_data.price
                
            item = self.item_service.update_item(item_id, **update_data)
            if not item:
                raise HTTPException(status_code=404, detail="Item not found")
                
            return ItemResponse.from_entity(item)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
    
    async def delete_item(self, item_id: int) -> None:
        """Delete an item"""
        success = self.item_service.delete_item(item_id)
        if not success:
            raise HTTPException(status_code=404, detail="Item not found")
        return None
