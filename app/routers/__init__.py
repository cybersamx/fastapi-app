from app.routers.locations import router as locations_router
from app.routers.root import router as root_router

__all__ = [
    "root_router",
    "locations_router",
]
