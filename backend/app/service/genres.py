from sqlalchemy.orm import Session
from fastapi import HTTPException
from typing import get_args

from app.config import Genre, settings
from app.db.models import User, UserGenreScore


GENRES = frozenset(get_args(Genre))


def genres_from_tags(tags: list[str]) -> list[Genre]:
    genres = sorted(GENRES.intersection(tags))
    return list(genres)


def add_user_genres(db: Session, user_id: int, genres: list[Genre]):
    for genre in genres:
        score = UserGenreScore(
            user_id=user_id, genre=genre,
            score=settings.onboarding_genre_score
        )
        db.add(score)
        db.commit()
