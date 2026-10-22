from datetime import datetime
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.item import Item
from app.schemas.items import ItemCreate, ItemUpdate

class ItemRepository:
    """Read and write Item rows through one SQLAlchemy session."""

    def __init__(self, session: Session):
        self.session = session

    def list_all(self) -> list[Item]:
        statement = select(Item).order_by(Item.item_id)
        return list(self.session.scalars(statement))

    def get_by_id(self, item_id: int) -> Item | None:
        return self.session.get(Item, item_id)

    def count_by_owner_today(self, owner_id: int, start_of_day: datetime) -> int:
        statement = select(func.count()).where(
            Item.item_owner == owner_id,
            Item.created_at >= start_of_day
        )
        return self.session.scalar(statement) or 0

    def create(self, data: ItemCreate, owner_id: int) -> Item:
        item = Item(**data.model_dump(), item_owner=owner_id)
        self.session.add(item)
        self.session.flush()
        return item

    def replace(self, item: Item, data: ItemUpdate) -> Item:
        for field, value in data.model_dump().items():
            setattr(item, field, value)
        self.session.flush()
        return item

    def delete(self, item: Item) -> None:
        self.session.delete(item)