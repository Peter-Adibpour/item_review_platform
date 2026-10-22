from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.auth.dependencies import ADMIN_RESPONSES, AUTHENTICATED_RESPONSES, AdminUser, CurrentUser
from app.database.session import get_db
from app.exceptions import ReviewNotFoundError, ItemNotFoundError, DailyLimitExceededError
from app.models.review import Review
from app.schemas.reviews import ReviewCreate, ReviewResponse, ReviewUpdate
from app.services.reviews import ReviewService

router = APIRouter(prefix="/reviews", tags=["Reviews"])
DatabaseSession = Annotated[Session, Depends(get_db)]

def review_not_found() -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Review not found")

@router.get("", response_model=list[ReviewResponse], responses=AUTHENTICATED_RESPONSES)
def list_reviews(current_user: CurrentUser, session: DatabaseSession) -> list[Review]:
    return ReviewService(session).list_reviews()

@router.get("/{review_id}", response_model=ReviewResponse, responses={**AUTHENTICATED_RESPONSES, 404: {"description": "Review not found"}})
def get_review(review_id: int, current_user: CurrentUser, session: DatabaseSession) -> Review:
    try:
        return ReviewService(session).get_review(review_id)
    except ReviewNotFoundError:
        raise review_not_found() from None

@router.post("", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED, responses={**AUTHENTICATED_RESPONSES, 404: {"description": "Item not found"}, 429: {"description": "Daily limit exceeded"}})
def create_review(data: ReviewCreate, current_user: CurrentUser, session: DatabaseSession) -> Review:
    try:
        return ReviewService(session).create_review(data, user_id=current_user.user_id)
    except ItemNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found") from None
    except DailyLimitExceededError as e:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=str(e)) from None

@router.put("/{review_id}", response_model=ReviewResponse, responses={**ADMIN_RESPONSES, 404: {"description": "Review not found"}})
def replace_review(review_id: int, data: ReviewUpdate, admin_user: AdminUser, session: DatabaseSession) -> Review:
    try:
        return ReviewService(session).replace_review(review_id, data)
    except ReviewNotFoundError:
        raise review_not_found() from None

@router.delete("/{review_id}", status_code=status.HTTP_204_NO_CONTENT, responses={**ADMIN_RESPONSES, 404: {"description": "Review not found"}})
def delete_review(review_id: int, admin_user: AdminUser, session: DatabaseSession) -> Response:
    try:
        ReviewService(session).delete_review(review_id)
    except ReviewNotFoundError:
        raise review_not_found() from None
    return Response(status_code=status.HTTP_204_NO_CONTENT)