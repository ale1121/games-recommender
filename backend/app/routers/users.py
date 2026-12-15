from fastapi import APIRouter, Depends, HTTPException, Response, Request
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.db.db import get_db
from app.db.models import User as DBUser
from app.service import (
    users as users_service,
    genres as genres_service
)
from app.dto.user_dto import UserCreate, UserUpdate, UserResponse, UserGenres

router = APIRouter(prefix="/users")


# get all users
@router.get("/", response_model=list[UserResponse])
def get_users(db: Session = Depends(get_db)):
    return db.scalars(select(DBUser)).all()


# get user by id
@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    return users_service.get_user(db, user_id)


# get user genres and scores
@router.get("/{user_id}/genres", response_model=UserGenres)
def get_user_genres(user_id: int, db: Session = Depends(get_db)):
    # ensure user exists
    users_service.get_user(db, user_id)

    return UserGenres(
        user_id=user_id,
        genres=genres_service.get_user_genres(db, user_id)
    )


# create new user
@router.post("/", response_model=UserResponse, status_code=201)
async def add_user(
    request: Request, data: UserCreate, db: Session = Depends(get_db)
):
    user = DBUser(
        username=data.username,
        platforms=data.platforms
    )
    db.add(user)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(490, "Username already exists")

    genres_service.add_user_genres(db, user.id, data.top_genres)

    db.commit()
    db.refresh(user)

    # add to gorse
    await request.app.state.gorse.add_user(user)

    return user


# update user platforms
@router.patch("/{user_id}", response_model=UserResponse)
def update_user(user_id: int, data: UserUpdate, db: Session = Depends(get_db)):
    user = users_service.get_user(db, user_id)

    user.platforms = data.platforms

    db.commit()
    db.refresh(user)

    return user


# delete user
@router.delete("/{user_id}", status_code=204)
async def delete_user(
    request: Request, user_id: int, db: Session = Depends(get_db)
):
    user = users_service.get_user(db, user_id)

    db.delete(user)
    db.commit()

    # delete from gorse
    await request.app.state.gorse.delete_user(user_id)

    return Response(status_code=204)
