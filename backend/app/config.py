import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    gorse_url: str = os.getenv("GORSE_URL")
    gorse_timeout: float = 10.0

settings = Settings()
