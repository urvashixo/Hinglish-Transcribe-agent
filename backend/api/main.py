from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from transcription_agent.utils.logger import setup_logger

from api.routes import router

logger = setup_logger("lumin_api")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting LUMIN Transcription API ...")
    yield
    logger.info("Shutting down LUMIN Transcription API ...")


app = FastAPI(
    title="LUMIN – Lecture Understanding & Material Intelligence",
    description="Upload a lecture recording and receive a structured, timestamped transcript ready for downstream AI agents.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api/v1")
