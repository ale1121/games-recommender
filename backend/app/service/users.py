from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.db.models import User


def get_user(db: Session, user_id: int) -> User:
    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(404, "User not found")

    return user
