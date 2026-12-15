from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    gateway_port: int
    gateway_host: str
    storage_url: str
    storage_timeout: float = 2.0
    log_level: str = "INFO"
    diagnostic_token: str = Field(min_length=16)
