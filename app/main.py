from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import models
from app.database.base import Base
from app.database.session import engine
from app.routers.items import router as items_router
from app.routers.reviews import router as reviews_router
from app.routers.users import router as users_router

LOCAL_FRONTEND_ORIGINS = [
    "http://localhost:5500",
    "http://127.0.0.1:5500",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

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

app.add_middleware(
    CORSMiddleware,
    allow_origins=LOCAL_FRONTEND_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users_router)
app.include_router(items_router)
app.include_router(reviews_router)

@app.get("/health", tags=["General"])
def health_check() -> dict[str, str]:
    return {"status": "healthy"}