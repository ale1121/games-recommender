from fastapi import APIRouter, Request, Query

from app.recommender_engine.models import GorseScoredItem

router = APIRouter()

@router.get("/popular")
async def get_popular(
    request: Request,
    platforms: list[str] = Query(default=[]),
    genres: list[str] = Query(default=[]),
    n: int = 20
) -> list[GorseScoredItem]:
    return await request.app.state.gorse.get_popular(
        platforms=platforms,
        genres=genres,
        limit=n
    )

@router.get("/recommendations/{user_id}")
async def get_recommendations(
    request: Request,
    user_id: str,
    platforms: list[str] = Query(default=[]),
    genres: list[str] = Query(default=[]),
    n: int = 20
) -> list[str]:
    return await request.app.state.gorse.get_recommendations(
        user_id=user_id,
        platforms=platforms,
        genres=genres,
        limit=n
    )
