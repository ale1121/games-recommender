import logging
from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.recommender_engine.client import GorseClient
from app.db.db import init_db, engine as db_engine
from app.routers import (
    users, games, feedback, recommendations, search
)

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.gorse = GorseClient()
    init_db()
    yield
    await app.state.gorse.close()
    db_engine.dispose()


app = FastAPI(title="Video Games Recommender", lifespan=lifespan)


@app.get("/health")
async def health():
    return {"status": "ok"}

app.include_router(users.router)
app.include_router(games.router)
app.include_router(feedback.router)
app.include_router(recommendations.router)
app.include_router(search.router)
