from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    gateway_port: int
    storage_url: str
    storage_timeout: float = 2.0
    log_level: str = "INFO"
    diagnostic_token: str = "r7Q9n2L4p8V6t3M1x5Z0a7B2c9D4e6F8"
