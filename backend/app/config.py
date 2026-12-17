from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from typing import Literal, get_args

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

    top_genres_count: int = 3
    onboarding_genre_score : int = 5
    positive_interaction_threshold: int = 5
    niche_pct: float = 0.3
    niche_threshold: int = 1000

settings = Settings()


Platform = Literal["windows", "mac", "linux"]

Genre = Literal[
    "Action",
    "Adventure",
    "Casual",
    "Strategy",
    "RPG",
    "Puzzle",
    "Story Rich",
    "Shooter",
    "Horror",
    "Exploration",
    "Fantasy",
    "Arcade",
    "Combat",
    "Survival",
    "Sci-fi",
    "Simulation",
    "Indie",
    "Sports",
    "Racing",
    "Open World"
]
