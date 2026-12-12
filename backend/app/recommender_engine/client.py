import httpx

from app.config import settings
from app.recommender_engine.models import GorseScoredItem, GorseItem


POPULAR_ENDPOINT = "/api/non-personalized/popular"
RECOMMENDATION_ENDPOINT = "/api/recommend"


class GorseClient:
    def __init__(self):
        self.client = httpx.AsyncClient(
            base_url=settings.gorse_url,
            timeout=settings.gorse_timeout
        )


    async def close(self) -> None:
        await self.client.aclose()


    async def get_popular(
        self,
        user_id: str | None = None,
        genres: list[str] | None = None,
        platforms: list[str] | None = None,
        limit: int = 20,
        offset: int = 0
    ) -> list[GorseScoredItem]:
        params = self._build_params(genres, platforms, limit, offset, user_id)        
        response = await self.client.get(POPULAR_ENDPOINT, params=params)
        response.raise_for_status()

        return [GorseScoredItem.model_validate(item) for item in response.json()]


    async def get_recommendations(
        self,
        user_id: str,
        genres: list[str] | None = None,
        platforms: list[str] | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[str]:
        params = self._build_params(genres, platforms, limit, offset)        
        response = await self.client.get(f"{RECOMMENDATION_ENDPOINT}/{user_id}", params=params)
        response.raise_for_status()

        return response.json()


    def _build_params(
        self,
        genres: list[str] | None = None,
        platforms: list[str] | None = None,
        limit: int = 20,
        offset: int = 0,
        user_id: str | None = None
    ):
        params = {
            "n": limit,
            "offset": offset
        }

        categories = [f"genre:{g}" for g in genres] + [f"platform:{p}" for p in platforms]

        if categories:
            params["category"] = categories

        if user_id:
            params["user_id"] = user_id

        return params
