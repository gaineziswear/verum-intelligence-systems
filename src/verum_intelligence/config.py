from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")
    verum_env: str = "development"
    verum_database_path: str = "./data/verum_forecasts.sqlite3"
    verum_api_prefix: str = "/api/v1"
    xai_api_base_url: str = "https://api.x.ai/v1"
    xai_api_key: str | None = None
    xai_model: str = "grok-4.7"
    xai_timeout_seconds: float = 45.0
    @property
    def database_path(self) -> Path:
        return Path(self.verum_database_path)

@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
