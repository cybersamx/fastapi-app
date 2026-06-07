import asyncpg
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.db import get_conn
from app.models import Location, LocationCreate, LocationListResponse, LocationUpdate
from app.services.locations import LocationNotFoundError, LocationService

router = APIRouter(prefix="/locations", tags=["locations"])


def get_service(conn: asyncpg.Connection = Depends(get_conn)) -> LocationService:
    return LocationService(conn)


### Collection ###

@router.get("", response_model=LocationListResponse, summary="List locations")
async def list_locations(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    tag: str | None = Query(default=None, description="Filter by tag"),
    svc: LocationService = Depends(get_service),
) -> LocationListResponse:
    locations, total = await svc.list_locations(page=page, page_size=page_size, tag=tag)
    return LocationListResponse(locations=locations, total=total, page=page, page_size=page_size)


@router.post("", response_model=Location, status_code=status.HTTP_201_CREATED, summary="Create an location")
async def create_location(
    payload: LocationCreate,
    svc: LocationService = Depends(get_service),
) -> Location:
    return await svc.create_location(payload)


### Single resource ###

@router.get("/{location_id}", response_model=Location, summary="Get an location")
async def get_location(
    location_id: str,
    svc: LocationService = Depends(get_service),
) -> Location:
    try:
        return await svc.get_location(location_id)
    except LocationNotFoundError:
        raise HTTPException(status_code=404, detail=f"location '{location_id}' not found")


@router.patch("/{location_id}", response_model=Location, summary="Partially update an location")
async def update_location(
    location_id: str,
    payload: LocationUpdate,
    svc: LocationService = Depends(get_service),
) -> Location:
    try:
        return await svc.update_location(location_id, payload)
    except LocationNotFoundError:
        raise HTTPException(status_code=404, detail=f"Location '{location_id}' not found")


@router.delete("/{location_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete an location")
async def delete_location(
    location_id: str,
    svc: LocationService = Depends(get_service),
) -> None:
    try:
        await svc.delete_location(location_id)
    except LocationNotFoundError:
        raise HTTPException(status_code=404, detail=f"location '{location_id}' not found")
