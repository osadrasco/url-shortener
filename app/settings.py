from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="", case_sensitive=False)

    base_url: str = "http://localhost:8080"
    db_url: str = "sqlite:///./data/app.db"


settings = Settings()
