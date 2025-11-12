"""
Interfaces defining contracts for the domain layer.
"""

from .repositories import IItemRepository
from .services import IItemService

__all__ = [
    'IItemRepository',
    'IItemService'
]
