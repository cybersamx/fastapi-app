"""
Test configuration — runs against a real postgres instance.

Schema lifecycle
----------------
For now, the tests operate in function scope, with a fresh database per test.
This means that each test runs inside a transaction that is rolled back on
teardown — clean slate at zero rebuild cost.

Connection handling
-------------------
A fresh asyncpg connection is opened per test (no pool) to avoid event-loop
cross-contamination under pytest-asyncio's default function-scoped loops.

The FastAPI dependency `get_conn` is overridden to yield a connection whose
transaction wraps the test, so any writes the route handlers make are rolled
back with the test.

Quick start:
    docker compose -f docker-compose.test.yml up -d --wait
    uv run pytest
    docker compose -f docker-compose.test.yml down -v

Or simply runs: make test
"""

import os
from collections.abc import AsyncIterator

import asyncpg
import pytest
from httpx import ASGITransport, AsyncClient

from app.db.connection import get_conn
from app.main import create_app

### Connection string ###

# Required env var - This needs to match with the setting in docker-compose.test.yaml.
TEST_DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL", "postgresql://testuser:testpassword@localhost:5433/testdb",
)


### Per-test connection + transaction rollback ###

@pytest.fixture
async def db_conn() -> AsyncIterator[asyncpg.Connection]:
    """
    One raw asyncpg connection per test, wrapped in a transaction that is
    always rolled back — every test starts with a clean database state.
    """
    conn = await asyncpg.connect(TEST_DATABASE_URL)
    tx = conn.transaction()
    await tx.start()
    try:
        yield conn
    finally:
        await tx.rollback()
        await conn.close()


### FastAPI app + HTTP client ###

@pytest.fixture
def app(db_conn: asyncpg.Connection):
    """App with get_conn wired to the per-test rolled-back connection."""
    _app = create_app()

    async def _override() -> AsyncIterator[asyncpg.Connection]:
        yield db_conn

    _app.dependency_overrides[get_conn] = _override

    return _app


@pytest.fixture
async def client(app) -> AsyncIterator[AsyncClient]:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
