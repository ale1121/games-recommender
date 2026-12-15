from fastapi import APIRouter, Depends, Response, Request
from sqlalchemy.orm import Session

from app.db.db import get_db
from app.db.models import Game as DBGame
from app.service import (
    games as games_service,
    genres as genres_service,
    feedback as feedback_service
)

from app.dto.game_dto import GameCreate, GameResponse, GameWithFeedback

router = APIRouter(prefix="/games")


# get game by id
@router.get("/{game_id}", response_model=GameResponse)
def get_game(game_id: int, db: Session = Depends(get_db)):
    return games_service.get_game(db, game_id)


# get interacted games
@router.get("/", response_model=list[GameWithFeedback])
def get_interacted_games(user_id: int, db: Session = Depends(get_db)):
    return feedback_service.get_user_interacted_games(db, user_id)


# create new game
@router.post("/", response_model=GameResponse, status_code=201)
async def add_game(
    request: Request, data: GameCreate, db: Session = Depends(get_db)
) -> GameResponse:
    data.tags = [t.strip() for t in data.tags]
    game = DBGame(**data.model_dump())
    game.genres = genres_service.genres_from_tags(game.tags)

    db.add(game)
    db.commit()
    db.refresh(game)

    # add in gorse
    await request.app.state.gorse.add_item(game)

    return game


# delete game
@router.delete("/{game_id}", status_code=204)
async def delete_game(
    request: Request, game_id: int, db: Session = Depends(get_db)
):
    game = games_service.get_game(db, game_id)
    db.delete(game)
    db.commit()

    # delete from gorse
    await request.app.state.gorse.delete_item(game_id)

    return Response(status_code=204)
