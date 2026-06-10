from datetime import UTC, datetime
from typing import Any

from pydantic import BaseModel, Field

### Generic ###

class ErrorResponse(BaseModel):
    error: str
    detail: Any | None = None


### Health ###

class HealthResponse(BaseModel):
    status: str = "ok"
    version: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))


### Locations ###

class LocationBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=64)
    latitude: float = Field(..., gt=-90, lt=90)
    longitude: float = Field(..., gt=-180, lt=180)
    tags: list[str] = Field(default_factory=list)
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class LocationCreate(LocationBase):
    id: str | None = Field(default=None, min_length=1, max_length=36)


class LocationUpdate(BaseModel):
    id: str | None = Field(default=None, min_length=1, max_length=36)
    name: str | None = Field(default=None, min_length=1, max_length=64)
    latitude: float | None = Field(default=None, gt=-90, lt=90)
    longitude: float | None = Field(default=None, gt=-180, lt=180)
    tags: list[str] | None = Field(default_factory=list)
    updated_at: datetime | None = Field(default_factory=lambda: datetime.now(UTC))


class Location(LocationBase):
    id: str = Field(min_length=1, max_length=36)


class LocationListResponse(BaseModel):
    locations: list[Location]
    total: int
    page: int
    page_size: int
