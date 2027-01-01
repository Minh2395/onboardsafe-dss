from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=("../.env", ".env"), extra="ignore")
    database_url: str
    jwt_secret: str
    seed_password: str = ""  # empty = no demo users
    token_minutes: int = 60
    cors_origins: list[str] = ["http://localhost:5173"]

settings = Settings()