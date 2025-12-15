from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    class Config:
        env_file = "app/.env"
        env_file_encoding = "utf-8"

    LOG_LEVEL: str = "INFO"
    BACKEND_URL: str


settings = Settings()
