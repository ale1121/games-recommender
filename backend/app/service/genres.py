from sqlalchemy import select
from sqlalchemy.orm import Session
from typing import get_args

from app.config import Genre, settings
from app.db.models import UserGenreScore


GENRES = frozenset(get_args(Genre))


def genres_from_tags(tags: list[str]) -> list[Genre]:
    genres = sorted(GENRES.intersection(tags))
    return list(genres)


def add_user_genres(db: Session, user_id: int, genres: list[Genre]):
    for genre in genres:
        _add_user_genre(db, user_id, genre, settings.onboarding_genre_score)


def get_user_genres(
    db: Session, user_id: int, limit: int | None = None
) -> dict[str, int]:
    return dict(
        db.execute(
            select(UserGenreScore.genre, UserGenreScore.score)
            .where(UserGenreScore.user_id == user_id)
            .where(UserGenreScore.score > 0)
            .order_by(UserGenreScore.score.desc())
            .limit(limit)
        ).all()
    )


def update_user_genres(db: Session, user_id: int, genres: list[Genre], score: int):
    for genre in genres:
        genre_score = db.get(UserGenreScore, (user_id, genre))

        if genre_score is None:
            # add new genre for user
            genre_score = _add_user_genre(db, user_id, genre, 0)

        # update score
        genre_score.score += score
        

def _add_user_genre(db: Session, user_id: int, genre: Genre, score: int):
    genre_score = UserGenreScore(
        user_id=user_id, genre=genre, score=score
    )
    db.add(genre_score)
    return genre_score
