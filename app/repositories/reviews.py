from datetime import datetime
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.review import Review
from app.schemas.reviews import ReviewCreate, ReviewUpdate

class ReviewRepository:
    """Read and write Review rows through one SQLAlchemy session."""

    def __init__(self, session: Session):
        self.session = session

    def list_all(self) -> list[Review]:
        statement = select(Review).order_by(Review.review_id)
        return list(self.session.scalars(statement))

    def get_by_id(self, review_id: int) -> Review | None:
        return self.session.get(Review, review_id)

    def list_by_item(self, item_id: int) -> list[Review]:
        statement = select(Review).where(Review.item_id == item_id).order_by(Review.review_id)
        return list(self.session.scalars(statement))

    def count_by_user_today(self, user_id: int, start_of_day: datetime) -> int:
        statement = select(func.count()).where(
            Review.user_id == user_id,
            Review.created_at >= start_of_day
        )
        return self.session.scalar(statement) or 0

    def create(self, data: ReviewCreate, user_id: int) -> Review:
        review = Review(**data.model_dump(), user_id=user_id)
        self.session.add(review)
        self.session.flush()
        return review

    def replace(self, review: Review, data: ReviewUpdate) -> Review:
        for field, value in data.model_dump().items():
            setattr(review, field, value)
        self.session.flush()
        return review

    def delete(self, review: Review) -> None:
        self.session.delete(review)