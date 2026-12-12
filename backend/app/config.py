from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

ROOT_DIR = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT_DIR / ".env", extra="ignore")
    
    gorse_url: str
    gorse_timeout: float = 10.0

    db_user: str = Field(validation_alias="APP_DB_USER")
    db_password: str = Field(validation_alias="APP_DB_PASS")
    db_name: str = Field(validation_alias="APP_DB_NAME")
    db_host: str = Field(validation_alias="APP_DB_HOST")
    db_port: int = Field(validation_alias="APP_DB_PORT")

settings = Settings()
