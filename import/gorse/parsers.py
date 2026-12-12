
def parse_game(row):
    genres = [f"genre:{genre}" for genre in row["genres"]]
    platforms = [f"platform:{platform}" for platform in row["platforms"]]

    return {
        "ItemId": str(row["app_id"]),
        "Comment": row["title"],
        "IsHidden": False,
        "Labels": {
            "tags": row["tags"],
        },
        "Categories": genres + platforms,
        "Timestamp": row["date_release"].isoformat()
    }


def parse_user(row):
    return {
        "UserId": f"steam_{row['user_id']}"
    }


def parse_review(row):
    return {
        "ItemId": str(row["app_id"]),
        "UserId": f"steam_{row["user_id"]}",
        "FeedbackType": "like" if row["is_recommended"] else "dislike",
        "Value": 1,
        "Timestamp": row["date"].isoformat()
    }
