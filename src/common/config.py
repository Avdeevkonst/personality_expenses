from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Postgres
    PG_HOST: str = "postgres"
    PG_NAME: str = "expenses"
    PG_PORT: str = "5432"
    PG_USER: str = "postgres"
    PG_PASS: str = ""

    @property
    def db_url_postgresql(self) -> str:
        """Generate PostgreSQL connection URL."""
        return f"postgresql+asyncpg://{self.PG_USER}:{self.PG_PASS}@{self.PG_HOST}:{self.PG_PORT}/{self.PG_NAME}"


@lru_cache(maxsize=1)
def load_settings():
    return Settings()  # pyright: ignore[reportCallIssue]


settings = load_settings()
