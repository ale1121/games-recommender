import datetime as dt
from enum import Enum
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.db.models import Feedback, FeedbackType, Game
from app.dto.feedback_dto import GameFeedbackResponse
from app.dto.game_dto import GameWithFeedback
from app.service import (
    games as games_service,
    users as users_service
)


class FeedbackResult(str, Enum):
    CREATED = "created"
    UPDATED = "updated"


def get_user_game_feedback(
    db: Session, user_id: int, game_id: int
) -> Feedback:
    # raise 404 if game or user not found
    games_service.get_game(db, game_id)
    users_service.get_user(db, user_id)

    feedback = db.get(Feedback, (user_id, game_id))

    if feedback is None:
        raise HTTPException(404, "Feedback not found")

    return feedback


def get_game_feedback(db: Session, game_id: int) -> GameFeedbackResponse:
    # raise 404 if game not found
    games_service.get_game(db, game_id)

    likes, dislikes = db.execute(
        select(
            func.count().filter(Feedback.type == FeedbackType.LIKE),
            func.count().filter(Feedback.type == FeedbackType.DISLIKE)
        ).where(Feedback.game_id == game_id)
    ).one()

    return GameFeedbackResponse(
        game_id=game_id, likes=likes, dislikes=dislikes
    )


def add_or_replace_feedback(
    db: Session, user_id: int, game_id: int, feedback_type: FeedbackType
) -> tuple[Feedback, FeedbackResult]:
    # raise 404 if game or user not found
    games_service.get_game(db, game_id)
    users_service.get_user(db, user_id)

    feedback = db.get(Feedback, (user_id, game_id))

    if feedback is None:
        # add new feedback
        feedback = _add_feedback(db, user_id, game_id, feedback_type)
        result = FeedbackResult.CREATED

    elif feedback.type != feedback_type:
        # update existing feedback
        _update_feedback(db, feedback, feedback_type)
        result = FeedbackResult.UPDATED

    else:
        # the existing feedback is the same
        raise HTTPException(409, "This feedback already exists")

    db.commit()
    db.refresh(feedback)
    return feedback, result


def count_positive_user_interactions(db: Session, user_id: int) -> int:
    return db.scalar(
        select(func.count()).select_from(Feedback)
        .where(
            Feedback.user_id == user_id,
            Feedback.type == FeedbackType.LIKE
        )
    )


def get_user_interacted_games(db: Session, user_id: int) -> list[GameWithFeedback]:
    results = db.execute(
        select(Game, Feedback)
        .join(Feedback, Game.id == Feedback.game_id)
        .where(Feedback.user_id == user_id)
    ).all()

    return [
        GameWithFeedback(
            id=game.id, title=game.title, description=game.description,
            platforms=game.platforms, tags=game.tags, genres=game.genres,
            release_date=game.release_date, review_count=game.review_count,
            user_feedback=feedback.type
        )
        for game, feedback in results
    ]


def _add_feedback(
    db: Session, user_id: int, game_id: int, feedback_type: FeedbackType
) -> Feedback:
    feedback = Feedback(user_id=user_id, game_id=game_id, type=feedback_type)
    db.add(feedback)
    return feedback


def _update_feedback(
    db: Session, feedback: Feedback, feedback_type: FeedbackType
):
    feedback.type = feedback_type
    feedback.timestamp = dt.datetime.now()
