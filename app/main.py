from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.routes.reports import router as reports_router
from app.core.exceptions import (
    InvalidReportPeriodError,
    ReportGenerationError,
)


app = FastAPI(
    title="ReportForge",
    version="0.1.0",
)


app.include_router(reports_router)


@app.exception_handler(InvalidReportPeriodError)
async def invalid_report_period_exception_handler(
    request: Request,
    exc: InvalidReportPeriodError,
):
    return JSONResponse(
        status_code=400,
        content={
            "error": "INVALID_REPORT_PERIOD",
            "message": str(exc),
        },
    )


@app.exception_handler(ReportGenerationError)
async def report_generation_exception_handler(
    request: Request,
    exc: ReportGenerationError,
):
    return JSONResponse(
        status_code=500,
        content={
            "error": "REPORT_GENERATION_FAILED",
            "message": str(exc),
        },
    )