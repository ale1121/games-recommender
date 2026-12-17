import logging
import random
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.config import settings, Genre, Platform
from app.recommender_engine.client import GorseClient
from app.dto.recommendation_dto import (
    GameRecommendation, RecommendationsResponse, GameItemToItemResponse
)
from app.db.models import Game, User, Feedback
from app.service import (
    genres as genre_service,
    feedback as feedback_service
)


logger = logging.getLogger(__name__)


# get recommendations for user
async def get_recommendations(
    db: Session, client: GorseClient,
    user_id: int, n: int = 20
) -> RecommendationsResponse:
    user = db.get(User, user_id)

    niche_count = int(settings.niche_pct * n)

    # get user's top genres
    top_genres_scores = genre_service.get_user_genres(
        db, user.id, limit=settings.top_genres_count
    )
    top_genres = list(top_genres_scores.keys())

    # count positive user interactions
    positive_user_interactions = feedback_service.count_positive_user_interactions(db, user_id)

    # choose recommender strategy
    if positive_user_interactions < settings.positive_interaction_threshold:
        strategy = 'popular (cold-start)'
        personalized = await get_popular(db, client, n, top_genres, user.platforms)
    else:
        strategy = 'hybrid (regular)'
        personalized = await get_hybrid(db, client, user_id, n, user.platforms)

    # get niche games
    niche = get_niche(
        db, user_id, niche_count, top_genres, user.platforms,
        exclude_ids=[game.id for game in personalized]
    )

    personalized_count = n - len(niche)

    logger.info(f"n: {n}")
    logger.info(f"personalized: {[p.id for p in personalized]}")
    logger.info(f"niche: {[n.id for n in niche]}")

    # combine and shuffle results
    recommendations = personalized[:personalized_count] + niche
    random.shuffle(recommendations)

    return RecommendationsResponse(
        user_genres=top_genres_scores,
        user_platforms=user.platforms,
        positive_user_interactions=positive_user_interactions,
        positive_interaction_threshold=settings.positive_interaction_threshold,
        recommender_strategy=strategy,
        niche_pct=settings.niche_pct,
        recommendations=recommendations
    )


# get popular games from gorse
# filter by user genres and platforms
async def get_popular(
    db: Session, client: GorseClient,
    n: int, genres: list[Genre] = [], platforms: list[Platform] = []
) -> list[GameRecommendation]:

    results = await client.get_popular(
        genres=genres, platforms=platforms, limit=n
    )

    return [
        _build_game_rec(db.get(Game, r.id), source='popular', score=r.score)
        for r in results
    ]


# get hybrid recommendations from gorse
async def get_hybrid(
    db: Session, client: GorseClient,
    user_id: int, n: int, platforms: list[Platform]
) -> list[GameRecommendation]:

    game_ids = await client.get_recommendations(
        user_id=user_id, platforms=platforms, limit=n
    )

    return [
        _build_game_rec(db.get(Game, id), source='hybrid')
        for id in game_ids
    ]


# get niche games from db
# filter by genres and platforms
def get_niche(
    db: Session,
    user_id: int, n: int, genres: list[Genre], platforms: list[Platform],
    exclude_ids: list[int] = []
) -> list[GameRecommendation]:

    if n <= 0:
        return []


    interacted_games = (
        select(Feedback.game_id).where(Feedback.user_id == user_id)
    )

    conditions = [
        Game.id.not_in(exclude_ids),        # exclude gorse recommendations
        Game.id.not_in(interacted_games)    # exclude games already interacted with
    ]

    if platforms:
        conditions.append(Game.platforms.overlap(platforms))    # filter by platforms

    if genres:
        conditions.append(Game.genres.overlap(genres))          # filter by genres

    games = []

    for i in range(n):
        min_reviews = i * settings.niche_threshold // n
        max_reviews = (i + 1) * settings.niche_threshold // n

        game = db.scalars(
            select(Game)
            .where(
                *conditions,
                Game.review_count >= min_reviews,
                Game.review_count < max_reviews
            )
            .order_by(func.random())
            .limit(1)
        ).first()

        if game:
            games.append(game)

    return [
        _build_game_rec(game, source='niche')
        for game in games
    ]


async def get_item_to_item(
    db: Session, client: GorseClient, game_id: int, recommender: str
) -> list[GameItemToItemResponse]:
    results = await client.get_item_to_item(game_id, recommender)

    target_game = db.get(Game, game_id)

    similar_games = []

    for res in results:
        game = db.get(Game, res.id)
        similar_games.append(GameItemToItemResponse(
            id=game.id,
            title=game.title,
            score=res.score,
            common_tags=set(target_game.tags).intersection(set(game.tags))
        ))

    return similar_games


def _build_game_rec(
    game: Game, source: str, score: int | None = None
) -> GameRecommendation:
    return GameRecommendation(
        id=game.id,
        title=game.title,
        description=game.description,
        platforms=game.platforms,
        tags=game.tags,
        genres=game.genres,
        release_date=game.release_date,
        review_count=game.review_count,
        source=source,
        popularity_score=score
    )
