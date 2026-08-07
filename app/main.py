from fastapi import FastAPI

from app.api.routes.reports import router as reports_router
from app.core.config import get_settings


settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
)

app.include_router(reports_router)