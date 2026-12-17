from pydantic import BaseModel, ConfigDict, Field

class GorseScoredItem(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str = Field(alias="Id")
    score: float = Field(alias="Score")
