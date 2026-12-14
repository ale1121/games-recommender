import datetime as dt
from pydantic import BaseModel

from app.config import Platform, Genre


class GameRecommendation(BaseModel):
    id: int
    title: str
    description: str
    platforms: list[Platform]
    tags: list[str]
    genres: list[Genre]
    release_date: dt.date
    review_count: int
    source: str
    popularity_score: int | None = None


class RecommendationsResponse(BaseModel):
    user_genres: dict[Genre, int]
    user_platforms: list[Platform]
    user_interactions: int
    interaction_threshold: int
    recommender_strategy: str
    niche_pct: float
    recommendations: list[GameRecommendation]
