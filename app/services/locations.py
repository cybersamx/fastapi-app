"""
app/services/locations.py — location CRUD using raw SQL via asyncpg.

All queries live in db/queries/locations.sql and are loaded once at startup
by db/queries.py.  This module only maps asyncpg Record objects to
Pydantic schemas and handles the "not found" case.
"""

import uuid
from datetime import UTC, datetime

import asyncpg

from app.db.queries import get_query
from app.models.schemas import Location, LocationCreate, LocationUpdate


class LocationNotFoundError(Exception):
    pass


### asyncpg Record → Pydantic schema ###

def _to_location(row: asyncpg.Record) -> Location:
    return Location(
        id=row["id"],
        name=row["name"],
        latitude=row["latitude"],
        longitude=row["longitude"],
        tags=list(row["tags"]),
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


### Service ###

class LocationService:
    def __init__(self, conn: asyncpg.Connection) -> None:
        self._conn = conn


    async def list_locations(
        self,
        *,
        page: int = 1,
        page_size: int = 20,
        tag: str | None = None,
    ) -> tuple[list[Location], int]:
        offset = (page - 1) * page_size

        if tag:
            rows = await self._conn.fetch(
                get_query("list_locations_by_tag"), tag, page_size, offset
            )
            total: int = await self._conn.fetchval(
                get_query("count_locations_by_tag"), tag
            )
        else:
            rows = await self._conn.fetch(
                get_query("list_locations"), page_size, offset
            )
            total = await self._conn.fetchval(get_query("count_locations"))

        return [_to_location(r) for r in rows], total


    async def get_location(self, location_id: str) -> Location:
        row = await self._conn.fetchrow(get_query("get_location"), location_id)
        if row is None:
            raise LocationNotFoundError(location_id)

        return _to_location(row)


    async def create_location(self, payload: LocationCreate) -> Location:
        now = datetime.now(UTC)
        row = await self._conn.fetchrow(
            get_query("create_location"),
            str(uuid.uuid4()),
            payload.name,
            payload.latitude,
            payload.longitude,
            payload.tags,
            now,
            now,
        )

        return _to_location(row)


    async def update_location(self, location_id: str, payload: LocationUpdate) -> Location:
        # Confirm the row exists first so we can return 404 vs 200 correctly.
        existing = await self._conn.fetchrow(get_query("get_location"), location_id)
        if existing is None:
            raise LocationNotFoundError(location_id)

        row = await self._conn.fetchrow(
            get_query("update_location"),
            location_id,
            payload.name,
            payload.latitude,
            payload.longitude,
            payload.tags,
            datetime.now(UTC),
        )

        return _to_location(row)

    async def delete_location(self, location_id: str) -> None:
        deleted_id = await self._conn.fetchval(get_query("delete_location"), location_id)
        if deleted_id is None:
            raise LocationNotFoundError(location_id)
