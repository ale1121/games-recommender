import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    gorse_url: str = os.getenv("GORSE_URL")
    gorse_timeout: float = 10.0

    db_user: str = os.getenv("DB_USER")
    db_password: str = os.getenv("DB_PASS")
    db_name: str = os.getenv("DB_NAME")
    db_host: str = os.getenv("DB_HOST")
    db_port: int = os.getenv("DB_PORT")

settings = Settings()
