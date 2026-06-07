from enum import StrEnum
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(StrEnum):
    development = "development"
    production = "production"
    test = "test"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        # Read environment-specific overrides from .env.{ENVIRONMENT}
        # e.g. .env.development, .env.production
        extra="ignore",
    )

    app_name: str = "FastAPI Boilerplate"
    app_version: str = "0.1.0"
    environment: Environment = Environment.development
    debug: bool = False

    # Server
    port: int = 8080
    host: str = "0.0.0.0"

    # CORS
    allowed_origins: list[str] = ["*"]

    ### Database (development / test) ###
    # Used when environment != production. Build a standard DSN.
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "appdb"
    db_user: str = "appuser"
    db_password: str = "apppassword"

    ### Database (production) ###
    prod_db_host: str = "localhost"
    prod_db_port: int = 5432
    prod_db_name: str = "appdb"
    prod_db_user: str = "appuser"
    prod_db_password: str = "apppassword"
    use_cloud_sql_in_prod: bool = False

    ### Pool settings (apply to all environments) ###
    db_pool_size: int = 5
    db_max_overflow: int = 10
    db_pool_timeout: int = 30

    @property
    def is_production(self) -> bool:
        return self.environment == Environment.production


    @property
    def is_development(self) -> bool:
        return self.environment == Environment.development


    @property
    def is_test(self) -> bool:
        return self.environment == Environment.test


    @property
    def dev_database_url(self) -> str:
        """Standard asyncpg DSN used in dev and test."""
        return (
            f"postgresql+asyncpg://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"
        )


    @property
    def prod_database_url(self) -> str:
        """Standard asyncpg DSN used in production."""
        return (
            f"postgresql+asyncpg://{self.prod_db_user}:{self.prod_db_password}"
            f"@{self.prod_db_host}:{self.prod_db_port}/{self.prod_db_name}"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()


# Module-level singleton for convenience
settings = get_settings()
