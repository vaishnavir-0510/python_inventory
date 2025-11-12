from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional
from pydantic import BaseModel, Field
from datetime import datetime

from src.domain.entities import Item
from src.application.services import ItemService

router = APIRouter(prefix="/items", tags=["items"])

# Request/Response Models
class ItemBase(BaseModel):
    name: str
    description: Optional[str] = None
    quantity: int = Field(..., ge=0, description="Must be a non-negative integer")
    price: float = Field(..., ge=0, description="Must be a non-negative number")

class ItemCreate(ItemBase):
    pass

class ItemUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    quantity: Optional[int] = Field(None, ge=0)
    price: Optional[float] = Field(None, ge=0)

class ItemResponse(ItemBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# Helper function to convert domain model to response model
def item_to_response(item: Item) -> ItemResponse:
    return ItemResponse(
        id=item.id,
        name=item.name,
        description=item.description,
        quantity=item.quantity,
        price=item.price,
        created_at=item.created_at,
        updated_at=item.updated_at
    )

@router.post("/", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
async def create_item(
    item: ItemCreate,
    item_service: ItemService = Depends()
):
    """Create a new item"""
    try:
        new_item = item_service.create_item(
            name=item.name,
            description=item.description,
            quantity=item.quantity,
            price=item.price
        )
        return item_to_response(new_item)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{item_id}", response_model=ItemResponse)
async def read_item(
    item_id: int,
    item_service: ItemService = Depends()
):
    """Get item by ID"""
    item = item_service.get_item(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item_to_response(item)

@router.get("/", response_model=List[ItemResponse])
async def list_items(
    skip: int = 0,
    limit: int = 100,
    item_service: ItemService = Depends()
):
    """List all items with pagination"""
    items = item_service.list_items()[skip : skip + limit]
    return [item_to_response(item) for item in items]

@router.put("/{item_id}", response_model=ItemResponse)
async def update_item(
    item_id: int,
    item_update: ItemUpdate,
    item_service: ItemService = Depends()
):
    """Update an item"""
    update_data = item_update.dict(exclude_unset=True)
    try:
        updated_item = item_service.update_item(item_id, **update_data)
        if not updated_item:
            raise HTTPException(status_code=404, detail="Item not found")
        return item_to_response(updated_item)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(
    item_id: int,
    item_service: ItemService = Depends()
):
    """Delete an item"""
    success = item_service.delete_item(item_id)
    if not success:
        raise HTTPException(status_code=404, detail="Item not found")
    return None

@router.post("/{item_id}/inventory", response_model=ItemResponse)
async def update_inventory(
    item_id: int,
    quantity_change: int = Field(..., description="Positive or negative number to adjust inventory"),
    item_service: ItemService = Depends()
):
    """Update item inventory level"""
    try:
        updated_item = item_service.update_inventory(item_id, quantity_change)
        if not updated_item:
            raise HTTPException(status_code=404, detail="Item not found")
        return item_to_response(updated_item)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
