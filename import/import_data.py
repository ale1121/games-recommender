from pathlib import Path
import pyarrow.parquet as pq
import requests
from tqdm import tqdm

from parsers import parse_game, parse_user, parse_review


ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data" / "processed"

GORSE_URL = "http://localhost:8088"

BATCH_SIZE = 1000


def import_parquet(filename, parse, endpoint, method, session):
    file = pq.ParquetFile(DATA_DIR / filename)
    total_rows = file.metadata.num_rows

    print(f"Importing {filename}: {total_rows} rows")

    with tqdm(total=total_rows, unit="rows") as progress:
        for batch in file.iter_batches(batch_size=BATCH_SIZE):
            rows = batch.to_pylist()
            payload = [parse(row) for row in rows]

            response = session.request(
                method, f"{GORSE_URL}/{endpoint}",
                json=payload,
                timeout=120
            )

            if not response.ok:
                print(f"Import error: {response.text}")
                response.raise_for_status()

            progress.update(len(rows))


def main():
    session = requests.Session()

    import_parquet("games.parquet", parse_game, "/api/items", "POST", session)
    import_parquet("users.parquet", parse_user, "/api/users", "POST", session)
    import_parquet("reviews.parquet", parse_review, "/api/feedback", "PUT", session)


if __name__ == "__main__":
    main()
