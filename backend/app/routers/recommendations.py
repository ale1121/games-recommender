from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.orm import Session

from app.db.db import get_db

from app.service import (
    recommendations as recommendation_service
)

from app.dto.recommendation_dto import (
    RecommendationsResponse, GameItemToItemResponse
)

router = APIRouter()


# get recommendations for user
@router.get("/recommend/{user_id}", response_model=RecommendationsResponse)
async def get_recommendations(
    request: Request,
    user_id: int,
    n: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db)
) -> RecommendationsResponse:
    return await recommendation_service.get_recommendations(
        db, request.app.state.gorse, user_id, n
    )


# get similar games by tags
@router.get("/tag-similarity", response_model=list[GameItemToItemResponse])
async def get_tag_similarity(
    request: Request,
    game_id: int,
    db: Session = Depends(get_db)
) -> list[GameItemToItemResponse]:
    return await recommendation_service.get_item_to_item(
        db, request.app.state.gorse, game_id, 'tag-similarity'
    )


# get similar games by users
@router.get("/user-similarity", response_model=list[GameItemToItemResponse])
async def get_user_similarity(
    request: Request,
    game_id: int,
    db: Session = Depends(get_db)
) -> list[GameItemToItemResponse]:
    return await recommendation_service.get_item_to_item(
        db, request.app.state.gorse, game_id, 'user-similarity'
    )
