from datetime import datetime, time, timezone
from sqlalchemy.orm import Session

from app.exceptions import ItemNotFoundError, ReviewNotFoundError, DailyLimitExceededError
from app.models.review import Review
from app.repositories.items import ItemRepository
from app.repositories.reviews import ReviewRepository
from app.schemas.reviews import ReviewCreate, ReviewUpdate


class ReviewService:
    """Coordinate Review rules, repositories, and transactions."""

    def __init__(self, session: Session):
        self.session = session
        self.review_repository = ReviewRepository(session)
        self.item_repository = ItemRepository(session)

    def _require_item(self, item_id: int) -> None:
        if self.item_repository.get_by_id(item_id) is None:
            raise ItemNotFoundError

    def list_reviews(self) -> list[Review]:
        return self.review_repository.list_all()

    def get_review(self, review_id: int) -> Review:
        review = self.review_repository.get_by_id(review_id)
        if review is None:
            raise ReviewNotFoundError
        return review

    def list_item_reviews(self, item_id: int) -> list[Review]:
        self._require_item(item_id)
        return self.review_repository.list_by_item(item_id)

    def create_review(self, data: ReviewCreate, user_id: int) -> Review:
        self._require_item(data.item_id)

        # Calculate the start of the current day in UTC
        start_of_day = datetime.combine(
            datetime.now(timezone.utc).date(), 
            time.min
        ).replace(tzinfo=timezone.utc)
        
        # Enforce the daily limit
        count = self.review_repository.count_by_user_today(user_id, start_of_day)
        if count >= 5:
            raise DailyLimitExceededError("Maximum of 5 reviews can be submitted per day.")

        try:
            review = self.review_repository.create(data, user_id)
            self.session.commit()
            self.session.refresh(review)
            return review
        except Exception:
            self.session.rollback()
            raise

    def replace_review(self, review_id: int, data: ReviewUpdate) -> Review:
        review = self.get_review(review_id)
        try:
            updated_review = self.review_repository.replace(review, data)
            self.session.commit()
            self.session.refresh(updated_review)
            return updated_review
        except Exception:
            self.session.rollback()
            raise

    def delete_review(self, review_id: int) -> None:
        review = self.get_review(review_id)
        try:
            self.review_repository.delete(review)
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

def submit_review(db_session, item_id: int, rating: int, comment: str = ""):
    """
    Validates and submits an item review to the database.
    """
    if not isinstance(rating, int):
        raise ValueError("Rating must be an integer")
    if rating < 1 or rating > 5:
        raise ValueError("Rating must be between 1 and 5")
    if len(comment) > 500:
        raise ValueError("Comment exceeds 500 characters")

    # External dependency: Database insertion
    db_session.execute(
        "INSERT INTO reviews (item_id, rating, comment) VALUES (:item_id, :rating, :comment)",
        {"item_id": item_id, "rating": rating, "comment": comment}
    )
    db_session.commit()
    return True


import os

# Feature Flag: Default is False so the unfinished feature stays hidden
ENABLE_ADVANCED_SCORING = os.getenv("ENABLE_ADVANCED_SCORING", "False").lower() == "true"

def get_average_rating(item_id: int, db_session):
    if ENABLE_ADVANCED_SCORING:
        # Half-finished feature code goes here safely
        return 5.0

    # Existing standard logic goes here
    reviews = db_session.execute(
        "SELECT rating FROM reviews WHERE item_id = :id",
        {"id": item_id}
    ).fetchall()

    if not reviews:
        return 0.0

    total = sum(r.rating for r in reviews)
    return round(total / len(reviews), 1)