from datetime import datetime, time, timezone
from sqlalchemy.orm import Session

from app.exceptions import ItemNotFoundError, DailyLimitExceededError
from app.models.item import Item
from app.repositories.items import ItemRepository
from app.schemas.items import ItemCreate, ItemUpdate


class ItemService:
    """Coordinate Item rules, repositories, and transactions."""

    def __init__(self, session: Session):
        self.session = session
        self.item_repository = ItemRepository(session)

    def list_items(self) -> list[Item]:
        return self.item_repository.list_all()

    def get_item(self, item_id: int) -> Item:
        item = self.item_repository.get_by_id(item_id)
        if item is None:
            raise ItemNotFoundError
        return item

    def create_item(self, data: ItemCreate, owner_id: int) -> Item:
        # Calculate the start of the current day in UTC
        start_of_day = datetime.combine(
            datetime.now(timezone.utc).date(), 
            time.min
        ).replace(tzinfo=timezone.utc)
        
        # Enforce the daily limit
        count = self.item_repository.count_by_owner_today(owner_id, start_of_day)
        if count >= 5:
            raise DailyLimitExceededError("Maximum of 5 items can be created per day.")

        try:
            item = self.item_repository.create(data, owner_id)
            self.session.commit()
            self.session.refresh(item)
            return item
        except Exception:
            self.session.rollback()
            raise

    def replace_item(self, item_id: int, data: ItemUpdate) -> Item:
        item = self.get_item(item_id)
        try:
            updated_item = self.item_repository.replace(item, data)
            self.session.commit()
            self.session.refresh(updated_item)
            return updated_item
        except Exception:
            self.session.rollback()
            raise

    def delete_item(self, item_id: int) -> None:
        item = self.get_item(item_id)
        try:
            self.item_repository.delete(item)
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise