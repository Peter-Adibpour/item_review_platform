from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, RedirectResponse
from scalar_fastapi import get_scalar_api_reference

from app import models
from app.database.base import Base
from app.database.session import engine
from app.routers.items import router as items_router
from app.routers.reviews import router as reviews_router
from app.routers.users import router as users_router

@asynccontextmanager
async def lifespan(application: FastAPI):
    # Automatically create tables for defined ORM models
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(
    title="Item Review API",
    description="An API for managing items and submitting daily reviews.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(users_router)
app.include_router(items_router)
app.include_router(reviews_router)

@app.get("/health", tags=["General"])
def health_check() -> dict[str, str]:
    return {"status": "healthy"}


@app.get("/scalar", include_in_schema=False)
def scalar_api_reference() -> HTMLResponse:
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title=app.title,
        dark_mode=True,
    )


@app.get("/", include_in_schema=False)
def root_redirect() -> RedirectResponse:
    return RedirectResponse(url="/scalar")