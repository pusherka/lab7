from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    storage_port: int
    storage_host: str
    database_url: str
    log_level: str = "INFO"
