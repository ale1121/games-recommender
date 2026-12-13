from fastapi import APIRouter, Depends, Response, status, Request
from sqlalchemy.orm import Session

from app.db.db import get_db
from app.db.models import FeedbackType
from app.service import (
    feedback as feedback_service,
    genres as genres_service
)

from app.dto.feedback_dto import FeedbackRequest, FeedbackResponse, GameFeedbackResponse

router = APIRouter(prefix="/games/{game_id}/feedback")


# get feedback for user and game
@router.get("/{user_id}", response_model=FeedbackResponse)
def get_feedback(game_id: int, user_id: int, db: Session = Depends(get_db)):
    return feedback_service.get_user_game_feedback(db, user_id, game_id)


# get likes and dislikes for game
@router.get("/", response_model=GameFeedbackResponse)
def get_game_feedback(game_id: int, db: Session = Depends(get_db)):
    return feedback_service.get_game_feedback(db, game_id)


# add feedback
@router.put("/", response_model=FeedbackResponse)
async def add_feedback(
    request: Request, game_id: int, data: FeedbackRequest,
    response: Response, db: Session = Depends(get_db)
):
    feedback, result = feedback_service.add_or_replace_feedback(
        db, data.user_id, game_id, data.type
    )

    genre_score_update = 1 if feedback.type == FeedbackType.LIKE else -1

    if result == feedback_service.FeedbackResult.UPDATED:
        # feedback updated
        response.status_code = status.HTTP_200_OK
        genre_score_update *= 2
        await request.app.state.gorse.delete_feedback(
            data.user_id, game_id,
            'like' if data.type == FeedbackType.DISLIKE else 'dislike'
        )
    else:
        # feedback created
        response.status_code = status.HTTP_201_CREATED
        feedback.game.review_count += 1

    # update user genre scores
    genres_service.update_user_genres(
        db, data.user_id, feedback.game.genres, genre_score_update
    )

    db.commit()

    await request.app.state.gorse.add_feedback(feedback)
    
    return feedback


# remove feedback
@router.delete("/{user_id}", status_code=204)
async def remove_feedback(
    request: Request, game_id: int, user_id: int, db: Session = Depends(get_db)
):
    feedback = feedback_service.get_user_game_feedback(db, user_id, game_id)

    feedback.game.review_count -= 1

    genre_score_update = -1 if feedback.type == FeedbackType.LIKE else 1

    # update user genre scores
    genres_service.update_user_genres(
        db, user_id, feedback.game.genres, genre_score_update
    )

    db.delete(feedback)
    db.commit()

    await request.app.state.gorse.delete_feedback(
        feedback.user_id, feedback.game_id, feedback.type.value
    )

    return Response(status_code=204)
