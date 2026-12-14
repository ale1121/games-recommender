import sys
from pathlib import Path
import pandas as pd
from tqdm import tqdm
from sqlalchemy.dialects.postgresql import insert

ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data" / "processed"

sys.path.insert(0, str(ROOT_DIR / "backend"))

from app.db.db import init_db, session
from app.db.models import Game

BATCH_SIZE = 1000


def load_games():
    # load games and reviews
    games = pd.read_parquet(DATA_DIR / "games.parquet")
    print(f"Loaded {len(games)} games")
    reviews = pd.read_parquet(DATA_DIR / "reviews.parquet", columns=["app_id"])
    print(f"Loaded {len(reviews)} reviews")

    # count reviews per game
    review_counts = reviews.groupby("app_id").size()

    games["review_count"] = (
        games["app_id"].map(review_counts).fillna(0).astype(int)
    )

    print(f"Computed review counts")

    # rename columns to match db schema
    games = games.rename(columns={
        "app_id": "id",
        "date_release": "release_date"
    })

    return games.to_dict(orient="records")


def import_games(games):
    total = len(games)

    print(f"Importing games to database")

    with tqdm(total=total) as progress:
        for i in range(0, total, BATCH_SIZE):
            batch = games[i : i + BATCH_SIZE]
            import_batch(batch)
            progress.update(len(batch))


def import_batch(batch):
    stmt = insert(Game).values(batch)
    stmt = stmt.on_conflict_do_nothing(index_elements=["id"])

    with session.begin() as db:
        db.execute(stmt)


def main():
    init_db()

    games = load_games()
    import_games(games)


if __name__ == "__main__":
    main()
