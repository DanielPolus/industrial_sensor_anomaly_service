from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.alert_routes import router as alert_router
from app.api.dashboard_routes import router as dashboard_router
from app.api.health_routes import router as health_router
from app.api.history_routes import router as history_router
from app.api.machine_routes import router as machine_router
from app.api.prediction_routes import router as prediction_router
from app.api.reading_routes import router as reading_router
from app.core.config import settings
from app.db.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    init_db()
    yield


app = FastAPI(
    title=settings.app_name,
    description=(
        "Backend service for monitoring industrial equipment, "
        "classifying machine status, and generating anomaly alerts."
    ),
    version=settings.app_version,
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(health_router)
app.include_router(machine_router)
app.include_router(reading_router)
app.include_router(prediction_router)
app.include_router(history_router)
app.include_router(alert_router)
app.include_router(dashboard_router)