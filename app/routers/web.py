from fastapi import APIRouter, Depends, Form, Request, status
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import ValidationError
from sqlalchemy.orm import Session
from typing import Annotated

from app.auth.users import AuthenticatedUser, Role, demo_token_for, get_user_for_token
from app.database.session import get_db
from app.exceptions import (
    DailyLimitExceededError,
    ItemNotFoundError,
    ReviewNotFoundError,
    UserNotFoundError,
)
from app.models.review import Review
from app.schemas.items import ItemCreate
from app.schemas.reviews import ReviewCreate
from app.services.items import ItemService
from app.services.reviews import ReviewService
from app.services.users import UserService

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")
DatabaseSession = Annotated[Session, Depends(get_db)]

MOCK_USER_COOKIE = "mock_user"
NOTICES = {
    "item-created": "Item created.",
    "review-submitted": "Review submitted.",
}
EMPTY_ITEM_FORM = {"item_name": "", "item_category": "item", "item_description": ""}
EMPTY_REVIEW_FORM = {"rate": "", "review_text": ""}
DOMAIN_ERRORS = (UserNotFoundError, ItemNotFoundError, ReviewNotFoundError, DailyLimitExceededError)


def mock_user_choices() -> list[AuthenticatedUser]:
    choices: list[AuthenticatedUser] = []
    for role in Role:
        user = get_user_for_token(demo_token_for(role))
        if user is not None:
            choices.append(user)
    return choices


def user_from_selector(selector: str | None) -> AuthenticatedUser | None:
    if not selector:
        return None
    try:
        role = Role(selector)
    except ValueError:
        return get_user_for_token(selector)
    return get_user_for_token(demo_token_for(role))


def resolve_mock_user(request: Request, form_role: str | None = None) -> AuthenticatedUser:
    for candidate in (form_role, request.query_params.get("mock_user"), request.cookies.get(MOCK_USER_COOKIE)):
        user = user_from_selector(candidate)
        if user is not None:
            return user
    member = get_user_for_token(demo_token_for(Role.MEMBER))
    if member is None:
        raise RuntimeError("The mock member user is not configured.")
    return member


def remember_user(response, user: AuthenticatedUser):
    response.set_cookie(
        MOCK_USER_COOKIE,
        user.role.value,
        httponly=True,
        samesite="lax",
        path="/",
    )
    return response


def render_page(request: Request, name: str, user: AuthenticatedUser, context: dict, status_code: int = 200):
    payload = {
        "current_user": user,
        "mock_users": mock_user_choices(),
        "error": None,
        "notice": None,
        "field_errors": {},
        **context,
    }
    response = templates.TemplateResponse(request, name, payload, status_code=status_code)
    return remember_user(response, user)


def redirect_to(user: AuthenticatedUser, url: str) -> RedirectResponse:
    response = RedirectResponse(url=url, status_code=status.HTTP_303_SEE_OTHER)
    return remember_user(response, user)


def notice_from(request: Request) -> str | None:
    return NOTICES.get(request.query_params.get("notice", ""))


def user_path(user: AuthenticatedUser, path: str, notice: str | None = None) -> str:
    query = f"mock_user={user.role.value}"
    if notice:
        query = f"{query}&notice={notice}"
    return f"{path}?{query}"


def domain_message(exc: Exception) -> str:
    if str(exc):
        return str(exc)
    if isinstance(exc, ItemNotFoundError):
        return "That item could not be found."
    if isinstance(exc, ReviewNotFoundError):
        return "That review could not be found."
    if isinstance(exc, UserNotFoundError):
        return "That user could not be found."
    if isinstance(exc, DailyLimitExceededError):
        return "You have reached the daily limit for this action."
    return "The request could not be completed."


def validation_details(exc: ValidationError) -> tuple[str, dict[str, str]]:
    field_errors: dict[str, str] = {}
    for error in exc.errors():
        field = str(error["loc"][0]) if error["loc"] else "form"
        field_errors.setdefault(field, error["msg"])
    return "Please fix the highlighted fields.", field_errors


def display_name(session: Session, user_id: int) -> str:
    try:
        return UserService(session).get_user(user_id).user_name
    except UserNotFoundError:
        return f"User {user_id}"


def registered_user_message(session: Session, user: AuthenticatedUser) -> str | None:
    try:
        UserService(session).get_user(user.user_id)
    except UserNotFoundError:
        return (
            f"Active mock user '{user.username}' (id {user.user_id}) is not registered. "
            "Create that user with the API before adding items or reviews."
        )
    return None


def average_rating(reviews: list[Review]) -> float | None:
    if not reviews:
        return None
    return round(sum(review.rate for review in reviews) / len(reviews), 1)


def catalog_entries(session: Session) -> list[dict]:
    items = ItemService(session).list_items()
    grouped: dict[int, list[Review]] = {}
    for review in ReviewService(session).list_reviews():
        grouped.setdefault(review.item_id, []).append(review)
    entries = []
    for item in items:
        item_reviews = grouped.get(item.item_id, [])
        entries.append(
            {
                "item": item,
                "owner_name": display_name(session, item.item_owner),
                "average_rating": average_rating(item_reviews),
                "review_count": len(item_reviews),
            }
        )
    return entries


def load_item_detail(session: Session, item_id: int):
    try:
        item = ItemService(session).get_item(item_id)
    except ItemNotFoundError:
        return None, []
    reviews = ReviewService(session).list_item_reviews(item_id)
    detailed = []
    for review in reviews:
        review.author_name = display_name(session, review.user_id)
        detailed.append(review)
    return item, detailed


def parse_rate(raw: str) -> int:
    stripped = raw.strip()
    if stripped == "":
        raise ValueError("Rating is required.")
    if not stripped.lstrip("-").isdigit():
        raise ValueError("Rating must be a whole number from 0 to 10.")
    return int(stripped)


@router.get("/", include_in_schema=False)
def catalog_page(request: Request, session: DatabaseSession):
    user = resolve_mock_user(request)
    return render_page(
        request,
        "index.html",
        user,
        {"catalog": catalog_entries(session), "notice": notice_from(request)},
    )


@router.get("/ui/items/new", include_in_schema=False)
def new_item_page(request: Request):
    user = resolve_mock_user(request)
    return render_page(
        request,
        "item_form.html",
        user,
        {"form": EMPTY_ITEM_FORM, "notice": notice_from(request)},
    )


@router.post("/ui/items/new", include_in_schema=False)
def create_item_page(
    request: Request,
    session: DatabaseSession,
    item_name: str = Form(""),
    item_category: str = Form("item"),
    item_description: str = Form(""),
    mock_user: str = Form(""),
):
    user = resolve_mock_user(request, mock_user or None)
    form = {
        "item_name": item_name,
        "item_category": item_category or "item",
        "item_description": item_description,
    }
    missing_user = registered_user_message(session, user)
    if missing_user:
        return render_page(
            request,
            "item_form.html",
            user,
            {"form": form, "error": missing_user},
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    try:
        data = ItemCreate(
            item_name=item_name,
            item_category=form["item_category"],
            item_description=item_description,
        )
    except ValidationError as exc:
        summary, field_errors = validation_details(exc)
        return render_page(
            request,
            "item_form.html",
            user,
            {"form": form, "error": summary, "field_errors": field_errors},
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    try:
        item = ItemService(session).create_item(data, owner_id=user.user_id)
    except DailyLimitExceededError as exc:
        return render_page(
            request,
            "item_form.html",
            user,
            {"form": form, "error": domain_message(exc)},
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        )
    except DOMAIN_ERRORS as exc:
        return render_page(
            request,
            "item_form.html",
            user,
            {"form": form, "error": domain_message(exc)},
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    return redirect_to(user, user_path(user, f"/ui/items/{item.item_id}", "item-created"))


@router.get("/ui/items/{item_id}", include_in_schema=False)
def item_detail_page(item_id: int, request: Request, session: DatabaseSession):
    user = resolve_mock_user(request)
    item, reviews = load_item_detail(session, item_id)
    if item is None:
        return render_page(
            request,
            "item_detail.html",
            user,
            {
                "item": None,
                "reviews": [],
                "owner_name": None,
                "average_rating": None,
                "form": EMPTY_REVIEW_FORM,
                "error": "That item could not be found.",
            },
            status_code=status.HTTP_404_NOT_FOUND,
        )
    return render_page(
        request,
        "item_detail.html",
        user,
        {
            "item": item,
            "reviews": reviews,
            "owner_name": display_name(session, item.item_owner),
            "average_rating": average_rating(reviews),
            "form": EMPTY_REVIEW_FORM,
            "notice": notice_from(request),
        },
    )


@router.post("/ui/items/{item_id}/reviews", include_in_schema=False)
def submit_item_review(
    item_id: int,
    request: Request,
    session: DatabaseSession,
    rate: str = Form(""),
    review_text: str = Form(""),
    mock_user: str = Form(""),
):
    user = resolve_mock_user(request, mock_user or None)
    item, reviews = load_item_detail(session, item_id)
    form = {"rate": rate, "review_text": review_text}
    context = {
        "item": item,
        "reviews": reviews,
        "owner_name": display_name(session, item.item_owner) if item is not None else None,
        "average_rating": average_rating(reviews),
        "form": form,
    }
    if item is None:
        context["error"] = "That item could not be found."
        return render_page(request, "item_detail.html", user, context, status_code=status.HTTP_404_NOT_FOUND)

    missing_user = registered_user_message(session, user)
    if missing_user:
        context["error"] = missing_user
        return render_page(request, "item_detail.html", user, context, status_code=status.HTTP_400_BAD_REQUEST)

    try:
        parsed_rate = parse_rate(rate)
    except ValueError as exc:
        context["error"] = "Please fix the highlighted fields."
        context["field_errors"] = {"rate": str(exc)}
        return render_page(request, "item_detail.html", user, context, status_code=status.HTTP_400_BAD_REQUEST)

    try:
        data = ReviewCreate(item_id=item_id, rate=parsed_rate, review_text=review_text)
    except ValidationError as exc:
        summary, field_errors = validation_details(exc)
        context["error"] = summary
        context["field_errors"] = field_errors
        return render_page(request, "item_detail.html", user, context, status_code=status.HTTP_400_BAD_REQUEST)

    try:
        ReviewService(session).create_review(data, user_id=user.user_id)
    except DailyLimitExceededError as exc:
        context["error"] = domain_message(exc)
        return render_page(
            request,
            "item_detail.html",
            user,
            context,
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        )
    except ItemNotFoundError as exc:
        context["error"] = domain_message(exc)
        return render_page(request, "item_detail.html", user, context, status_code=status.HTTP_404_NOT_FOUND)
    except DOMAIN_ERRORS as exc:
        context["error"] = domain_message(exc)
        return render_page(request, "item_detail.html", user, context, status_code=status.HTTP_400_BAD_REQUEST)

    return redirect_to(user, user_path(user, f"/ui/items/{item_id}", "review-submitted"))
