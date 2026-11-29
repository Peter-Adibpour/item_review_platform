from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app import models
from app.database.base import Base
from app.database.session import engine
from app.routers.items import router as items_router
from app.routers.reviews import router as reviews_router
from app.routers.users import router as users_router
from app.routers.web import router as web_router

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
app.include_router(web_router)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/health", tags=["General"])
def health_check() -> dict[str, str]:
    return {"status": "healthy"}