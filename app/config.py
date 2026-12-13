"""Settings read from environment variables. Names match compose.dev.yml and envs/*/values-catalog.yaml."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = 'postgresql://catalog_svc:dev@localhost:5432/mc'
    redis_url: str = 'redis://localhost:6379/0'

    @property
    def sqlalchemy_url(self) -> str:
        """The same DATABASE_URL as everywhere else, pointed at the psycopg 3 driver."""
        url = self.database_url
        for prefix in ('postgresql://', 'postgres://'):
            if url.startswith(prefix):
                return 'postgresql+psycopg://' + url[len(prefix):]
        return url


settings = Settings()
