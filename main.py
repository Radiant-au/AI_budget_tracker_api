from contextlib import asynccontextmanager
from threading import Lock

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.routers import transactions


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.transcription_service = None
    app.state.transcription_startup_error = None
    app.state.transcription_service_lock = Lock()
    yield


app = FastAPI(title="AI Budget Tracker", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.cors_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(transactions.router)
