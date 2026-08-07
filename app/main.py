from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.exceptions import ReportGenerationError


app = FastAPI(
    title="ReportForge",
    version="0.1.0",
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