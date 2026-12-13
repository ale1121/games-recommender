import datetime as dt
from pydantic import BaseModel, ConfigDict

from app.db.models import FeedbackType


class FeedbackResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: int
    game_id: int
    type: FeedbackType
    timestamp: dt.datetime


class GameFeedbackResponse(BaseModel):
    game_id: int
    likes: int
    dislikes: int


class FeedbackRequest(BaseModel):
    user_id: int
    type: FeedbackType
