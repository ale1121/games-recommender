from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.recommender_engine.client import GorseClient
from app.db.db import init_db, engine as db_engine
from app.routers import recommender, users, games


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

app.include_router(recommender.router)
app.include_router(users.router)
app.include_router(games.router)
