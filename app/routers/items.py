from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.auth.dependencies import ADMIN_RESPONSES, AUTHENTICATED_RESPONSES, AdminUser, CurrentUser
from app.database.session import get_db
from app.exceptions import ItemNotFoundError, DailyLimitExceededError
from app.models.item import Item
from app.schemas.items import ItemCreate, ItemResponse, ItemUpdate
from app.services.items import ItemService

router = APIRouter(prefix="/items", tags=["Items"])
DatabaseSession = Annotated[Session, Depends(get_db)]

def item_not_found() -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")

@router.get("", response_model=list[ItemResponse], responses=AUTHENTICATED_RESPONSES)
def list_items(current_user: CurrentUser, session: DatabaseSession) -> list[Item]:
    return ItemService(session).list_items()

@router.get("/{item_id}", response_model=ItemResponse, responses={**AUTHENTICATED_RESPONSES, 404: {"description": "Item not found"}})
def get_item(item_id: int, current_user: CurrentUser, session: DatabaseSession) -> Item:
    try:
        return ItemService(session).get_item(item_id)
    except ItemNotFoundError:
        raise item_not_found() from None

@router.post("", response_model=ItemResponse, status_code=status.HTTP_201_CREATED, responses={**AUTHENTICATED_RESPONSES, 429: {"description": "Daily limit exceeded"}})
def create_item(data: ItemCreate, current_user: CurrentUser, session: DatabaseSession) -> Item:
    try:
        return ItemService(session).create_item(data, owner_id=current_user.user_id)
    except DailyLimitExceededError as e:
        raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=str(e)) from None

@router.put("/{item_id}", response_model=ItemResponse, responses={**ADMIN_RESPONSES, 404: {"description": "Item not found"}})
def replace_item(item_id: int, data: ItemUpdate, admin_user: AdminUser, session: DatabaseSession) -> Item:
    try:
        return ItemService(session).replace_item(item_id, data)
    except ItemNotFoundError:
        raise item_not_found() from None

@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT, responses={**ADMIN_RESPONSES, 404: {"description": "Item not found"}})
def delete_item(item_id: int, admin_user: AdminUser, session: DatabaseSession) -> Response:
    try:
        ItemService(session).delete_item(item_id)
    except ItemNotFoundError:
        raise item_not_found() from None
    return Response(status_code=status.HTTP_204_NO_CONTENT)