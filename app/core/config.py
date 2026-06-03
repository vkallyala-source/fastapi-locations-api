from pydantic import ConfigDict
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )

    database_url: str
    environment: str = "development"
    log_level: str = "INFO"


settings = Settings()