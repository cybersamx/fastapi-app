"""
Dev / test  → standard TCP pool to a local or Docker Postgres.
Production  → Google Cloud SQL Python Connector (encrypted mTLS tunnel,
              no proxy, no IP whitelisting).
"""

import logging
from collections.abc import AsyncIterator
from typing import Any

import asyncpg

from app.config import settings

logger = logging.getLogger(__name__)

_pool: asyncpg.Pool | None = None
_connector: Any | None = None   # Cloud SQL Connector instance (prod only)


### Pool builders ###

async def _build_dev_pool() -> asyncpg.Pool:
    """Plain TCP pool — dev and test."""
    dsn = settings.dev_database_url.replace("postgresql+asyncpg://", "postgresql://")
    logger.info("DB: connecting via TCP (environment=%s)", settings.environment)
    return await asyncpg.create_pool(
        dsn,
        min_size=2,
        max_size=settings.db_pool_size + settings.db_max_overflow,
        command_timeout=settings.db_pool_timeout,
        max_inactive_connection_lifetime=300,
    )


async def _build_prod_cloud_sql_pool() -> tuple[asyncpg.Pool, Any]:
    """
        Cloud SQL Connector pool — production only.

        The connector authenticates via ADC / Workload Identity and opens an
        mTLS socket, then hands the raw asyncpg connection to our pool.
        Required env vars: CLOUD_SQL_INSTANCE, DB_USER, DB_PASSWORD, DB_NAME.
        """
    from google.cloud.sql.connector import Connector

    logger.info(
        "DB: connecting via Cloud SQL Connector (instance=%s)",
        settings.cloud_sql_instance,
    )
    connector = Connector()

    async def _connect(**_kwargs: Any) -> asyncpg.Connection:
        return await connector.connect_async(
            settings.cloud_sql_instance,
            "asyncpg",
            user=settings.db_user,
            password=settings.db_password,
            db=settings.db_name,
        )

    pool = await asyncpg.create_pool(
        connect=_connect,
        min_size=2,
        max_size=settings.db_pool_size + settings.db_max_overflow,
        command_timeout=settings.db_pool_timeout,
        max_inactive_connection_lifetime=300,
    )

    return pool, connector


async def _build_prod_dsn() -> asyncpg.Pool:
    logger.info("DB: connecting via TCP (environment=%s)", settings.environment)

    return await asyncpg.create_pool(
        settings.prod_database_url,
        min_size=2,
        max_size=settings.db_pool_size + settings.db_max_overflow,
        command_timeout=settings.db_pool_timeout,
        max_inactive_connection_lifetime=300,
    )


async def _build_prod_pool() -> tuple[asyncpg.Pool, Any]:
    if settings.use_cloud_sql_in_prod:
        return await _build_prod_cloud_sql_pool()

    return await _build_prod_dsn(), None


### Lifecycle ###

async def init_db() -> None:
    """Create the connection pool.  Call once in the FastAPI lifespan at app startup."""
    global _pool, _connector

    if settings.is_production:
        _pool, _connector = await _build_prod_pool()
    else:
        _pool = await _build_dev_pool()

    logger.info("Connection pool ready (environment=%s)", settings.environment)


async def close_db() -> None:
    """Drain and close the pool.  Call once in the FastAPI lifespan when the server receives a SIGTERM signal."""
    global _pool, _connector

    if _pool:
        await _pool.close()
        logger.info("Connection pool closed")
    if _connector is not None:
        await _connector.close_async()
        logger.info("Cloud SQL Connector closed")

    _pool = None
    _connector = None


### FastAPI dependency ###

async def get_conn() -> AsyncIterator[asyncpg.Connection]:
    """
    Yield one connection from the pool for the duration of a request.
    The connection is returned to the pool when the request finishes
    (whether it succeeds or raises an exception).

    Usage:
        async def my_route(conn: asyncpg.Connection = Depends(get_conn)):
            row = await conn.fetchrow("SELECT ...")
    """
    if _pool is None:
        raise RuntimeError("Database pool not initialised — was init_db() called?")

    async with _pool.acquire() as conn:
        yield conn
