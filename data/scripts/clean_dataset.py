import duckdb
from pathlib import Path

from common import load_csv, load_json, save_parquet, table_count

ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data"
INPUT_DIR = DATA_DIR / "raw"
OUTPUT_DIR = DATA_DIR / "cleaned"
DB_PATH = DATA_DIR / "dataset-clean.duckdb"


def load_dataset(db):
    load_csv(
        db, 'games', str(INPUT_DIR / 'games.csv'),
        columns=['app_id', 'title', 'date_release', 'win', 'mac', 'linux', 'steam_deck']
    )
    load_csv(
        db, 'reviews', str(INPUT_DIR / 'recommendations.csv'),
        columns=['app_id', 'user_id', 'review_id', 'is_recommended', 'date']
    )
    load_csv(db, 'users', str(INPUT_DIR / 'users.csv'), columns=['user_id'])
    load_json(db, 'metadata', str(INPUT_DIR / 'games_metadata.json'))


def merge_games(db):
    # merge games.csv and games_metadata.json
    db.sql("""
        create or replace table games_merged as
        select
            g.app_id, g.title, g.date_release,
            m.description, m.tags,
            list_filter([
                case when g.win then 'windows' end,
                case when g.mac then 'mac' end,
                case when g.linux then 'linux' end,
                case when g.steam_deck then 'steam_deck' end
            ], lambda x: x is not null) as platforms
        from games g join metadata m on g.app_id = m.app_id
    """)

    print('\nMerged games and metadata')
    print(f'games_merged: {table_count(db, 'games_merged')}')


def remove_empty_fields(db):
    # remove games with empty description or tags
    db.sql("""
        delete from games_merged
        where
            description = ''
            or len(tags) = 0
            or title = ''
            or date_release is null
            or len(platforms) = 0
    """)

    print('\nRemoved games with empty metadata')
    print(f'games_merged: {table_count(db, 'games_merged')}')

    # cascade delete reviews + users
    remove_reviews_with_missing_game(db)
    remove_users_with_no_reviews(db)


def remove_reviews_with_missing_game(db):
    db.sql(f"""
        delete from reviews r
        where not exists (
            select 1 from games_merged g
            where g.app_id = r.app_id
        )
    """)

    print(f'reviews: {table_count(db, 'reviews')}')


def remove_users_with_no_reviews(db):
    db.sql(f"""
        delete from users u
        where not exists (
            select 1 from reviews r
            where r.user_id = u.user_id
        )
    """)

    print(f'users: {table_count(db, 'users')}')


def deduplicate_reviews(db):
    # remove reviews with the same user_id and app_id
    # keep only the latest review
    db.sql("""
        delete from reviews
        where rowid in (
            select rowid from reviews
            qualify row_number() over (
                partition by user_id, app_id
                order by date desc
            ) > 1
        )
    """)

    print('\nRemoved duplicate reviews')
    print(f'reviews: {table_count(db, 'reviews')}\n')


def save_results(db):
    # save cleaned dataset
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    save_parquet(db, 'games_merged', str(OUTPUT_DIR / 'games.parquet'))
    save_parquet(db, 'reviews', str(OUTPUT_DIR / 'reviews.parquet'))
    save_parquet(db, 'users', str(OUTPUT_DIR / 'users.parquet'))


def main():
    db = duckdb.connect(str(DB_PATH))

    try:
        db.execute("BEGIN TRANSACTION")

        load_dataset(db)
        merge_games(db)
        remove_empty_fields(db)
        deduplicate_reviews(db)

        db.execute("COMMIT")

    except Exception:
        db.execute("ROLLBACK")
        raise

    save_results(db)
    db.close()


if __name__ == "__main__":
    main()
