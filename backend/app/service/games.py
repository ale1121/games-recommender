from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.db.models import Game


def get_game(db: Session, game_id: int) -> Game:
    game = db.get(Game, game_id)

    if game is None:
        raise HTTPException(404, "Game not found")

    return game
