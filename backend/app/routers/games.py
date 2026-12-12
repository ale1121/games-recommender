from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.db.db import get_db
from app.db.models import Game as DBGame
from app.service import games as games_service

from app.dto.game_dto import GameCreate, GameResponse

router = APIRouter(prefix="/games")


# get game by id
@router.get("/{game_id}", response_model=GameResponse)
def get_game(game_id: int, db: Session = Depends(get_db)):
    return games_service.get_game(db, game_id)


# create new game
@router.post("/", response_model=GameResponse, status_code=201)
def add_game(data: GameCreate, db: Session = Depends(get_db)):
    game = DBGame(**data.model_dump())
    db.add(game)

    db.commit()
    db.refresh(game)

    return game


# delete game
@router.delete("/{game_id}", status_code=204)
def delete_game(game_id: int, db: Session = Depends(get_db)):
    game = games_service.get_game(db, game_id)

    db.delete(game)
    db.commit()

    return Response(status_code=204)
