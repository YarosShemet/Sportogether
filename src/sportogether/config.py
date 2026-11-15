from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Read from env vars (SPORTOGETHER_DATABASE_URL=...) or a local .env file."""

    model_config = SettingsConfigDict(env_prefix="SPORTOGETHER_", env_file=".env")

    database_url: str = "sqlite:///./sportogether.db"
