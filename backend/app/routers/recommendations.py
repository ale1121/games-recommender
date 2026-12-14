import logging
from fastapi import APIRouter, Depends, Request, Query
from sqlalchemy.orm import Session

from app.db.db import get_db

from app.service import (
    recommendations as recommendation_service
)

from app.dto.recommendation_dto import RecommendationsResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/recommend")


# get recommendations for user
@router.get("/{user_id}", response_model=RecommendationsResponse)
async def get_recommendations(
    request: Request,
    user_id: int,
    n: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db)
) -> RecommendationsResponse:
    return await recommendation_service.get_recommendations(
        db, request.app.state.gorse, user_id, n
    )
