from datetime import datetime, timezone
from sqlalchemy import String, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

class Item(Base):
    __tablename__ = "items"

    item_id: Mapped[int] = mapped_column(primary_key=True)
    item_name: Mapped[str] = mapped_column(String(120), nullable=False)
    item_category: Mapped[str] = mapped_column(String(50), nullable=False, default="item")
    item_description: Mapped[str] = mapped_column(String(500), nullable=False)
    item_owner: Mapped[int] = mapped_column(ForeignKey("users.user_id"), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    owner: Mapped["User"] = relationship(back_populates="items")
    reviews: Mapped[list["Review"]] = relationship(back_populates="item", cascade="all, delete-orphan")