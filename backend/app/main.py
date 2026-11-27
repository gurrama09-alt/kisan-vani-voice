from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db import init_db
from app.routes.health import router as health_router
from app.routes.history import router as history_router
from app.routes.prices import router as prices_router
from app.routes.query import router as query_router
from app.routes.voice import router as voice_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="KisanVani API",
    description="Voice-first Indian mandi price assistant API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/api")
app.include_router(query_router, prefix="/api")
app.include_router(prices_router, prefix="/api")
app.include_router(history_router, prefix="/api")
app.include_router(voice_router, prefix="/api")
