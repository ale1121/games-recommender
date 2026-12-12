from pydantic import BaseModel, Field, ConfigDict
from typing import Any
from datetime import datetime

class GorseItem(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    item_id: str = Field(alias="ItemId")
    is_hidden: bool = Field(default=False, alias="IsHidden")
    categories: list[str] = Field(default_factory=list, alias="Categories")
    timestamp: datetime = Field(alias="Timestamp")
    labels: dict[str, Any] = Field(default_factory=dict, alias="Labels")
    comment: str = Field(default="", alias="Comment")


class GorseUser(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    user_id: str = Field(alias="UserId")
    comment: str = Field(default="", alias="Comment")


class GorseFeedback(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    feedback_type: str = Field(alias="FeedbackType")
    user_id: str = Field(alias="UserId")
    item_id: str = Field(alias="ItemId")
    timestamp: datetime = Field(alias="Timestamp")


class GorseScoredItem(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str = Field(alias="Id")
    score: float = Field(alias="Score")
