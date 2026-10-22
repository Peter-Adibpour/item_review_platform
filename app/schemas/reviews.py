from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class ReviewBase(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    rate: int = Field(default=0, ge=0, le=10)
    review_text: str = Field(min_length=1, max_length=1000)

class ReviewCreate(ReviewBase):
    item_id: int = Field(gt=0)

class ReviewUpdate(ReviewBase):
    pass

class ReviewResponse(ReviewBase):
    model_config = ConfigDict(from_attributes=True)
    review_id: int
    user_id: int
    item_id: int
    created_at: datetime