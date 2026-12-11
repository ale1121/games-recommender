from fastapi import FastAPI


app = FastAPI(title="Video Games Recommender")


@app.get("/health")
async def health():
    return {"status": "ok"}

