from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth.dependencies import ADMIN_RESPONSES, AUTHENTICATED_RESPONSES, AdminUser, CurrentUser
from app.database.session import get_db
from app.exceptions import UserNotFoundError
from app.models.user import User
from app.schemas.users import UserCreate, UserResponse
from app.services.users import UserService

router = APIRouter(prefix="/users", tags=["Users"])
DatabaseSession = Annotated[Session, Depends(get_db)]

def user_not_found() -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

@router.get("/{user_id}", response_model=UserResponse, responses={**AUTHENTICATED_RESPONSES, 404: {"description": "User not found"}})
def get_user(user_id: int, current_user: CurrentUser, session: DatabaseSession) -> User:
    try:
        return UserService(session).get_user(user_id)
    except UserNotFoundError:
        raise user_not_found() from None

@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED, responses=ADMIN_RESPONSES)
def create_user(data: UserCreate, admin_user: AdminUser, session: DatabaseSession) -> User:
    return UserService(session).create_user(data)