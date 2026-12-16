import duckdb
from pathlib import Path

from common import load_parquet, save_parquet, table_count, duplicate_schema

ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data"
INPUT_DIR = DATA_DIR / "cleaned"
OUTPUT_DIR = DATA_DIR / "processed"
DB_PATH = DATA_DIR / "dataset-sample.duckdb"

TARGET_USERS = 50_000
TARGET_GAMES = 10_000
MIN_USER_REVIEWS = 5
MIN_GAME_REVIEWS = 10
SEED = 42

USER_GROUP_WEIGHTS = {
    "1": 0,
    "2-4": 0,
    "5-9": 1,
    "10-19": 3,
    "20-49": 10,
    "50-99": 20,
    "100-499": 30,
    "500-999": 20,
    "1000+": 0
}

GAME_GROUP_WEIGHTS = {
    '0': 0,
    '1-90': 1,
    '100-499': 2,
    '500-999': 2,
    '1000-4999': 2,
    '5000-9099': 3,
    '10000-99999': 3,
    '100000+': 10
}


def load_dataset(db):
    load_parquet(db, 'games', str(INPUT_DIR / 'games_clean_tags.parquet'))
    load_parquet(db, 'reviews', str(INPUT_DIR / 'reviews.parquet'))
    load_parquet(db, 'users', str(INPUT_DIR / 'users.parquet'))

    # add columns to calculate game popularity and user activity
    db.sql("""
        alter table games
        add column popularity_group varchar;

        alter table games
        add column reviews_count bigint default 0;

        alter table users
        add column activity_group varchar;

        alter table users
        add column reviews_count bigint default 0;
    """)


def compute_sample_group_counts(group_counts, target, weights={}):
    # calculate how many items from each group to include in the sample

    weighted_counts = {
        group: count * weights.get(group, 1)
        for group, count in group_counts.items()
    }

    total = sum(weighted_counts.values())

    target_counts = {}

    for group, _ in group_counts.items():
        proportion = weighted_counts[group] / total
        target_counts[group] = round(proportion * target)

    return target_counts


def compute_game_popularity(db, games_table, reviews_table):
    # count reviews for each game
    db.sql(f"""
        update {games_table} g
        set reviews_count = r.game_reviews
        from (
            select app_id, count(*) as game_reviews
            from {reviews_table}
            group by app_id
        ) r
        where g.app_id = r.app_id
    """)


def compute_game_popularity_groups(db, games_table):
    # group games by number of reviews
    db.sql(f"""
        update {games_table}
        set popularity_group = case
            when reviews_count = 0 then '0'
            when reviews_count < 100 then '1-99'
            when reviews_count < 500 then '100-499'
            when reviews_count < 1000 then '500-999'
            when reviews_count < 5000 then '1000-4999'
            when reviews_count < 10000 then '5000-9999'
            when reviews_count < 100000 then '10000-99999'
            else '100000+'
        end
    """)


def get_game_popularity_groups(db, games_table):
    # return the popularity groups with their game counts
    return db.sql(f"""
        select popularity_group, count(*) as game_count
        from {games_table}
        where reviews_count > {MIN_GAME_REVIEWS}
        group by popularity_group
        order by min(reviews_count)
    """)


def compute_user_activity(db, users_table, reviews_table):
    # count reviews for each user
    db.sql(f"""
        update {users_table} u
        set reviews_count = r.user_reviews
        from (
            select user_id, count(*) as user_reviews
            from {reviews_table}
            group by user_id
        ) r
        where u.user_id = r.user_id
    """)


def compute_user_activity_groups(db, users_table):
    # group users by number of reviews
    db.sql(f"""
        update {users_table}
        set activity_group = case
            when reviews_count = 1 then '1'
            when reviews_count < 5 then '2-4'
            when reviews_count < 10 then '5-9'
            when reviews_count < 20 then '10-19'
            when reviews_count < 50 then '20-49'
            when reviews_count < 100 then '50-99'
            when reviews_count < 500 then '100-499'
            when reviews_count < 1000 then '500-999'
            else '1000+'
        end
    """)


def get_user_activity_groups(db, users_table):
    # return activity groups with their user counts
    return db.sql(f"""
        select activity_group, count(*) as users_count
        from {users_table}
        group by activity_group
        order by min(reviews_count)
    """)


def sample_games(db):
    # group games by number of reviews
    compute_game_popularity(db, 'games', 'reviews')
    compute_game_popularity_groups(db, 'games')

    get_game_popularity_groups(db, 'games').show()

    # compute how many games to keep from each group
    group_counts = dict(get_game_popularity_groups(db, 'games').fetchall())
    target_counts = compute_sample_group_counts(
        group_counts, TARGET_GAMES, weights=GAME_GROUP_WEIGHTS
    )

    # create the games sample with a subset of games from each popularity group
    duplicate_schema(db, 'games', 'games_sample')
    for group, target_count in target_counts.items():
        db.execute("""
            insert into games_sample
            select * from games
            where popularity_group = ?
            order by hash(app_id, ?, app_id)
            limit ?
        """, [group, SEED, target_count])

    print('\nSelected games sample')
    print(f'games_sample: {table_count(db, 'games_sample')}')

    # create the reviews sample with the reviews for the selected games
    db.sql("""
        create or replace table reviews_sample as
        select r.* from reviews r
        semi join games_sample g using (app_id)
    """)

    get_game_popularity_groups(db, 'games_sample').show()


def sample_users(db):
    # count how many reviews each user has
    compute_user_activity(db, 'users', 'reviews_sample')

    # remove inactive users
    db.sql(f"""
        delete from users
        where reviews_count < {MIN_USER_REVIEWS}
    """)
    print(f'users: {table_count(db, 'users')}')

    # group users by number of reviews
    compute_user_activity_groups(db, 'users')

    get_user_activity_groups(db, 'users').show()

    # compute how many users to keep from each group
    group_counts = dict(get_user_activity_groups(db, 'users').fetchall())
    target_counts = compute_sample_group_counts(
        group_counts, TARGET_USERS, weights=USER_GROUP_WEIGHTS
    )

    # create the users sample with a subset of users from each activity group
    duplicate_schema(db, 'users', 'users_sample')
    for group, target_count in target_counts.items():
        db.execute("""
            insert into users_sample
            select * from users
            where activity_group = ?
            order by hash(user_id, ?), user_id
            limit ?
        """, [group, SEED, target_count])

    print('\nSelected users sample')
    print(f'users_sample: {table_count(db, 'users_sample')}')

    get_user_activity_groups(db, 'users_sample').show()

    # keep only reviews from the selected users
    db.sql(f"""
        delete from reviews_sample r
        where not exists (
            select 1 from users_sample u
            where u.user_id = r.user_id
        )
    """)
    print(f'reviews_sample: {table_count(db, 'reviews_sample')}\n')


def save_results(db):
    # save sampled dataset
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    save_parquet(
        db, 'games_sample', str(OUTPUT_DIR / 'games.parquet'),
        columns=['app_id', 'title', 'date_release', 'platforms', 'description', 'tags', 'genres'],
        order_by='date_release, app_id'
    )
    save_parquet(
        db, 'reviews_sample', str(OUTPUT_DIR / 'reviews.parquet'),
        order_by="date, review_id"
    )
    save_parquet(
        db, 'users_sample', str(OUTPUT_DIR / 'users.parquet'),
        columns=['user_id'], order_by="user_id"
    )


def main():
    db = duckdb.connect(str(DB_PATH))

    try:
        db.execute("BEGIN TRANSACTION")

        load_dataset(db)
        sample_games(db)
        sample_users(db)

        db.execute("COMMIT")

    except Exception:
        db.execute("ROLLBACK")
        raise

    save_results(db)
    db.close()


if __name__ == "__main__":
    main()
