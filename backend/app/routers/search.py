from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.db import get_db
from app.db.models import Game
from app.dto.game_dto import GameResponse
from app.config import Platform, Genre

import logging
logger = logging.getLogger(__name__)
router = APIRouter(prefix="/search")


@router.get("/", response_model=list[GameResponse])
def search_games(
    db: Session = Depends(get_db),
    q: str | None = Query(default=None),
    platforms: list[Platform] | None = Query(default=None),
    genres: list[Genre] | None = Query(default=None),
    tags: list[str] | None = Query(default=None),
    popularity_asc: bool = Query(default=None),
    limit: int = Query(default=20),
    offset: int = Query(default=0)
) -> list[GameResponse]:
    search = select(Game)

    if q:
        search = search.where(Game.title.icontains(q, autoescape=True))

    if platforms:
        search = search.where(Game.platforms.overlap(platforms))

    if genres:
        search = search.where(Game.genres.overlap(genres))

    if tags:
        search = search.where(Game.tags.overlap(tags))

    if popularity_asc:
        search = search.order_by(Game.review_count.asc(), Game.id)
    else:
        search = search.order_by(Game.review_count.desc(), Game.id)

    search = search.limit(limit).offset(offset)

    return list(db.scalars(search).all())
