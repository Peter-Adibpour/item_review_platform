from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class ItemBase(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    item_name: str = Field(min_length=1, max_length=120)
    item_category: str = Field(default="item", max_length=50)
    item_description: str = Field(min_length=1, max_length=500)

class ItemCreate(ItemBase):
    pass

class ItemUpdate(ItemBase):
    pass

class ItemResponse(ItemBase):
    model_config = ConfigDict(from_attributes=True)
    item_id: int
    item_owner: int
    created_at: datetime