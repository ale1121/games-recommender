import pandas as pd
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data"
INPUT_DIR = DATA_DIR / "cleaned"
OUTPUT_DIR = DATA_DIR / "cleaned"
TAG_RULES_DIR = DATA_DIR / "tag-rules"


def remove_games_with_excluded_tags(games):
    # remove games with tags in tags.excluded
    with open(TAG_RULES_DIR / "tags.excluded") as file:
        excluded_tags = {line.strip() for line in file}

    return games[
        ~games["tags"].apply(
            lambda tags: bool(excluded_tags.intersection(tags))
        )
    ]


def load_tag_changes():
    # load tags to remove
    with open(TAG_RULES_DIR / "tags.remove") as file:
        tags_remove = [line.strip() for line in file]

    # load tag replacements
    tags_replace = {}
    with open(TAG_RULES_DIR / "tags.replace", encoding="utf-8") as file:
        for line in file:
            tag, replacements = line.split(":", 1)
            tags_replace[tag.strip()] = [r.strip() for r in replacements.split(",")]

    return tags_remove, tags_replace


def clean_tags(tags, tags_remove, tags_replace):
    result = set()

    for tag in tags:
        # replace if a replacement exists
        result.update(tags_replace.get(tag, [tag]))

    # remove tags
    result.difference_update(tags_remove)

    return sorted(result)


def add_categories(games):
    # load categories
    with open(TAG_RULES_DIR / "tags.categories") as file:
        categories = {line.strip() for line in file}

    # Assign categories based on normalized tags
    games["categories"] = games["tags"].apply(
        lambda tags: sorted(set(tags) & categories)
    )


def main():
    games = pd.read_parquet(INPUT_DIR / "games.parquet")
    print(f"Loaded games from {INPUT_DIR / "games.parquet"}\ngames: {games.shape[0]}\n")

    # remove games with excluded tags
    games = remove_games_with_excluded_tags(games)
    print(f"Removed games with excluded tags\ngames: {games.shape[0]}\n")

    # replace and remove tags
    tags_remove, tags_replace = load_tag_changes()
    games["tags"] = games["tags"].apply(lambda t: clean_tags(t, tags_remove, tags_replace))
    print("Replaced and removed tags\n")

    # remove games with empty tags
    games = games[games["tags"].str.len() > 0]
    print(f"Removed games with empty tags\ngames: {games.shape[0]}\n")

    # add game categories
    add_categories(games)
    print("Added game categories\n")

    # save result
    games.to_parquet(OUTPUT_DIR / "games_clean_tags.parquet", index=False)
    print(f"Saved games to {OUTPUT_DIR / "games_clean_tags.parquet"}")


if __name__ == "__main__":
    main()
