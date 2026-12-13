import httpx

from app.config import settings
from app.db.models import Game, User, Feedback

import logging

logger = logging.getLogger(__name__)


POPULAR_ENDPOINT = "/api/non-personalized/popular"
RECOMMENDATION_ENDPOINT = "/api/recommend"

ITEMS_ENDPOINT = "/api/item"
USERS_ENPOINT = "/api/user"
FEEDBACK_ENDPOINT = "/api/feedback"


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
        user_id: int | None = None,
        genres: list[str] | None = None,
        platforms: list[str] | None = None,
        limit: int = 20,
        offset: int = 0
    ) -> list[int]:
        params = self._build_params(genres, platforms, limit, offset, user_id)        
        response = await self.client.get(POPULAR_ENDPOINT, params=params)
        response.raise_for_status()

        return [int(item["Id"]) for item in response.json()]


    async def get_recommendations(
        self,
        user_id: int,
        genres: list[str] | None = None,
        platforms: list[str] | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[int]:
        params = self._build_params(genres, platforms, limit, offset)        
        response = await self.client.get(
            f"{RECOMMENDATION_ENDPOINT}/{user_id}", params=params
        )
        response.raise_for_status()

        return [int(id) for id in response.json()]


    async def add_item(self, game: Game):
        payload = {
            "Categories": self._build_categories(game.genres, game.platforms),
            "Comment": game.title,
            "IsHidden": False,
            "ItemId": str(game.id),
            "Labels": {"tags": game.tags},
            "Timestamp": game.release_date.isoformat()
        }
   
        response = await self.client.post(ITEMS_ENDPOINT, json=payload)
        response.raise_for_status()

        logger.info(response.json())


    async def delete_item(self, item_id: int):
        response = await self.client.delete(f"{ITEMS_ENDPOINT}/{item_id}")
        response.raise_for_status()

        logger.info(response.json())


    async def add_user(self, user: User):
        payload = {
            "UserId": self._user_id_to_gorse(user.id),
            "Comment": user.username
        }

        response = await self.client.post(USERS_ENPOINT, json=payload)
        response.raise_for_status()

        logger.info(response.json())


    async def delete_user(self, user_id: int):
        response = await self.client.delete(
            f"{USERS_ENPOINT}/{self._user_id_to_gorse(user_id)}"
        )
        response.raise_for_status()

        logger.info(response.json())


    async def add_feedback(self, feedback: Feedback):
        payload = {
            "ItemId": str(feedback.game_id),
            "UserId": self._user_id_to_gorse(feedback.user_id),
            "FeedbackType": feedback.type.value,
            "Timestamp": feedback.timestamp.isoformat(),
            "Value": 1
        }

        logger.info(payload)

        response = await self.client.put(FEEDBACK_ENDPOINT, json=[payload])
        response.raise_for_status()

        logger.info(response.json())


    async def delete_feedback(self, user_id: int, item_id: int, type: str):
        response = await self.client.delete(
            f"{FEEDBACK_ENDPOINT}/{type}/{self._user_id_to_gorse(user_id)}/{item_id}"
        )
        response.raise_for_status()

        logger.info(response.json())


    def _user_id_to_gorse(self, user_id: int) -> str:
        return f"app_{user_id}"


    def _build_categories(
        self,
        genres: list[str] | None = None,
        platforms: list[str] | None = None
    ) -> list[str]:
        return [f"genre:{g}" for g in genres] + [f"platform:{p}" for p in platforms]


    def _build_params(
        self,
        genres: list[str] | None = None,
        platforms: list[str] | None = None,
        limit: int = 20,
        offset: int = 0,
        user_id: int | None = None
    ) -> dict:
        params = {
            "n": limit,
            "offset": offset
        }

        categories = self._build_categories(genres=genres, platforms=platforms)

        if categories:
            params["category"] = categories

        if user_id:
            params["user_id"] = self._user_id_to_gorse(user_id)

        return params
