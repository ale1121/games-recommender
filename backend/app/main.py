from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.recommender_engine.client import GorseClient
from app.routers import recommender


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.gorse = GorseClient()
    yield
    await app.state.gorse.close()


app = FastAPI(title="Video Games Recommender", lifespan=lifespan)


@app.get("/health")
async def health():
    return {"status": "ok"}

app.include_router(recommender.router)
