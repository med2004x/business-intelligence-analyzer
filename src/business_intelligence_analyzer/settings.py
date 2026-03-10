from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "business-intelligence-analyzer"
    app_host: str = "0.0.0.0"
    app_port: int = 8086
    log_level: str = "INFO"
    margin_target: float = 0.22
    growth_target: float = 0.15

    model_config = SettingsConfigDict(env_file=".env.example", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
