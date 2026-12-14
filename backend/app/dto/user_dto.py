from pydantic import BaseModel, ConfigDict, Field

from app.config import Genre, Platform, settings


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    platforms: list[Platform]


class UserCreate(BaseModel):
    username: str = Field(min_length=1, max_length=50)
    top_genres: list[Genre] = Field(max_length=settings.top_genres_count)
    platforms: list[Platform]


class UserUpdate(BaseModel):
    platforms: list[Platform]


class UserGenres(BaseModel):
    user_id: int
    genres: dict[Genre, int]
