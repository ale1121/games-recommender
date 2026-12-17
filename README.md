# Games Recommender

Hybrid recommendation system for video games, implemented using the [Gorse](https://gorse.io) recommendation engine.

## Recommendation System

The recommender system combines two components:
- **Hybrid recommender** (Gorse): combines content-based filtering (based on game tags) and item-based collaborative filtering
- **Long tail recommender** (Backend): includes less popular games from the user's top genres

All recommendations are also filtered by the user's platforms.

![Main Recommender](images/recommender.drawio.png)

### Cold Start

For new users, the Gorse hybrid recommender is replaced by a popular games recommender, filtered by the user's top categories. The system switches to the hybrid recommender when the user reaches `POSITIVE_INTERACTION_THRESHOLD` number of positive interactions.

### Long-Tail Inclusion

A number of less popular games (`NICHE_PCT`) are explicitly included in the recommendations.

These are chosen from games with less than `NICHE_THRESHOLD` reviews, which match the user's platforms and top genres. The niche recommender splits the long tail games by popularity groups, and includes one game from each group.

Example: Selecting 4 niche games. Separate niche games in 4 groups, and select one matching game from each group.

![Niche selection](images/niche-selection.drawio.png)


## Dataset

Source: [Game Recommendations on Steam | kaggle.com](https://www.kaggle.com/datasets/antonkozyriev/game-recommendations-on-steam)

- `games.csv`: Games data (title, release date, platforms)
- `games_metadata.json`: Additional game data (description, tags)
- `users.csv`: Steam users
- `recommendations.csv`: Historic interactions

### Data model

#### Games

Dataset games are imported into the app DB and Gorse. New games are saved in the DB and Gorse as well.

| DB Field | Gorse | Source | Details |
|----------|-------|--------|---------|
| id       | ItemId | `games.csv` | Identifies the game |
| title    | Comment | `games.csv` | Display info |
| description | - | `games_metadata.json` | Display info |
| platforms | Categories | `games.csv` | Platforms on which the game is available |
| tags | Labels.tags | `games_metadata.json` | Cleaned to reduce cardinality |
| genres | Categories | Selected from popular tags | Small number of genres for light scoring and filtering |
| releaase_date | Timestamp | `games.csv` | Display info |
| review_count | - | Counted from feedback | Quickly find least popular games |

#### Users

Dataset users are imported in Gorse. The DB only contains app users.

DB (app users only): id, username, platforms (manually selected)

Gorse: ID, from `games.csv` (dataset) / from db (app user)

#### Feedback

Historic dataset feedback imported in Gorse. The db only contains in-app generated feedback.

DB (app feedback only): user_id, game_id, type (Like/Dislike), timestamp

Dataset feedback: from `recommendations.csv`; feedback type (Like/Dislike) from `is_recommended` column (True/False)

### Preprocessig pipeline

1. **Enrich dataset**: consolidated games with empty values from Steam
2. **Clean dataset**:
    - Merge `games.csv` and `games_metadata.json`
    - Remove games with empty fields
    - Remove reviews with no corresponding game
    - Remove users with no reviews
    - Deduplicate reviews
3. **Process tags**:
    - Delete games (`tags.excluded`)
    - Replace tags (`tags.replace`)
    - Remove tags (`tags.remove`)
    - Compute genres from game tags (`tags.gernes`)
4. **Sample dataset**:
    - Sample games: group games by number of reviews and select a number of games from each popularity group
    - Sample users: group users by number of reviews and select a number of users from each activity group
    - Sample sizes:
        - Games: 50K -> 10K
        - Users: 14M -> 50K
        - Reviews: 40M -> 1M

Game Popularity Distribution:

![Game popularity Groups](images/game-popularity-groups.png)

**Processed dataset**: [data/processed/](data/processed/)

## User model

**Interactions**:
- User feedback about games (likes and dislikes)
- Database: `feedback` table
- Gorse: feedback
- Used for:
    - item-based cf (Gorse)
    - count user interactions (decide between cold-start and hybrid recommender)
    - exclude games already interacted with from recommendations
    - update user top genres

**Platforms**:
- The platforms the user owns: Windows, Mac, Linux
- Manually selected and editable
- Used for filtering games by platforms:
    - Gorse: category filtering
    - Backend: database filtering

**Genre Scores**:
- How much a user likes a certain genre
- Manual selection at onboarding assigns score `ONBOARDING_GENRE_SCORE` to the selected genres
- Scores are updated as the user interacts with more games:
    - user likes a game with genre Action => Action genre score increases
    - user dislikes a game with genre RPG => RPG genre score decreases
- Used for filtering games:
    - popular games recommender (Gorse, category filtering)
    - Niche games recommender (backend, database filtering)


## Gorse Configuration

```toml
# Popularity
[[recommend.non-personalized]]
name = "popular"
score = "count(feedback, .FeedbackType == 'like')"

# Item-based CF
[[recommend.item-to-item]]
name = "user-similarity"
type = "users"
column = ""

# Content-based filtering
[[recommend.item-to-item]]
name = "tag-similarity"
type = "tags"
column = "item.Labels.tags"

# Ranker
[recommend.ranker]
type = "fm" # factorization machines
recommenders = [
  "item-to-item/tag-similarity",
  "item-to-item/user-similarity"
]
```

Recommendations flow in Gorse dasboard:

![Recommendations flow](images/recommendations-flow.png)

## Setup

### Config
Create `.env` file and configure values if needed.
```bash
cp .env.example .env
```

### Run
```bash
docker compose up -d
```
or `podman compose up -d`


### Import data

Create venv and install python requirements.
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
Import dataset in app DB and Gorse.

```
./data/import.sh
```
If using podman instead of docker, use `./data/import.sh --podman`.

### Access

- Backend API: http://localhost:8000
- Backend API Docs: http://localhost:8000/docs
- Gorse Dashboard: http://loaclhost:8088
