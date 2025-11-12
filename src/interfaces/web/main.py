from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from typing import Generator, Optional

from src.infrastructure.persistence.database import Database
from src.infrastructure.persistence.repositories import SQLiteItemRepository
from src.application.services import ItemService
from src.interfaces.web.api.v1.endpoints import items as items_router


def get_database() -> Generator[Database, None, None]:
    """Dependency that provides a database connection"""
    db = Database()
    try:
        yield db
    finally:
        db.close()

def get_item_repository(db: Database = Depends(get_database)) -> SQLiteItemRepository:
    """Dependency that provides an item repository"""
    return SQLiteItemRepository(db)

def get_item_service(
    item_repo: SQLiteItemRepository = Depends(get_item_repository)
) -> ItemService:
    """Dependency that provides an item service"""
    return ItemService(item_repository=item_repo)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize resources
    db = Database()
    # Create tables if they don't exist
    db._create_tables()
    db.close()
    yield
    # Shutdown: Clean up resources
    pass

def create_app() -> FastAPI:
    """Create and configure the FastAPI application"""
    app = FastAPI(
        title="Inventory Management API",
        description="REST API for Inventory Management System",
        version="1.0.0",
        lifespan=lifespan
    )

    # Configure CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include API routers with dependency injection
    app.include_router(
        items_router.router,
        prefix="/api/v1",
        tags=["items"],
        dependencies=[Depends(get_item_service)]
    )

    # Dependency overrides for testing can be added here
    # app.dependency_overrides[get_item_service] = get_test_item_service

    return app

# Create the application instance
app = create_app()

# For running with uvicorn directly
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
