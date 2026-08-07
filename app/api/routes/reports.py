from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import AsyncSessionLocal
from app.repositories.report_repository import ReportRepository
from app.reports.pdf_generator import PDFReportGenerator
from app.schemas.report import ReportResponse
from app.services.report_cache import ReportCache
from app.services.report_service import ReportService


router = APIRouter(
    prefix="/reports",
    tags=["Reports"],
)


async def get_db_session():
    async with AsyncSessionLocal() as session:
        yield session


def get_report_service(
    session: AsyncSession = Depends(get_db_session),
) -> ReportService:
    repository = ReportRepository(session)

    cache = ReportCache()

    pdf_generator = PDFReportGenerator(
        "storage/reports"
    )

    return ReportService(
        repository=repository,
        cache=cache,
        pdf_generator=pdf_generator,
    )


@router.get(
    "/summary",
    response_model=ReportResponse,
)
async def get_report_summary(
    start_date: datetime = Query(...),
    end_date: datetime = Query(...),
    service: ReportService = Depends(
        get_report_service
    ),
) -> ReportResponse:
    """
    Generate a reporting summary for the requested period.
    """

    return await service.generate_report(
        start_date=start_date,
        end_date=end_date,
    )


@router.get(
    "/generate",
)
async def generate_report_pdf(
    start_date: datetime,
    end_date: datetime,
    service: ReportService = Depends(
        get_report_service
    ),
):
    """
    Generate a PDF report file.
    """

    return await service.generate_pdf_report(
        start_date=start_date,
        end_date=end_date,
    )