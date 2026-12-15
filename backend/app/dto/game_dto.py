import datetime as dt
from pydantic import BaseModel, ConfigDict, Field

from app.config import Genre, Platform
from app.db.models import FeedbackType


class GameResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    platforms: list[Platform]
    tags: list[str]
    genres: list[Genre]
    release_date: dt.date
    review_count: int


class GameCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str = Field(max_length=1000, default="")
    platforms: list[Platform] = Field(min_length=1)
    tags: list[str] = []
    release_date: dt.date = dt.datetime.now()


class GameWithFeedback(BaseModel):
    id: int
    title: str
    description: str
    platforms: list[Platform]
    tags: list[str]
    genres: list[Genre]
    release_date: dt.date
    review_count: int
    user_feedback: FeedbackType
