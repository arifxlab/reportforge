from datetime import datetime
from decimal import Decimal

from app.core.exceptions import InvalidReportPeriodError
from app.repositories.report_repository import ReportRepository
from app.reports.pdf_generator import PDFReportGenerator
from app.services.report_cache import ReportCache


class ReportService:
    """Business orchestration for generating reporting data."""

    def __init__(
        self,
        repository: ReportRepository,
        cache: ReportCache | None = None,
        pdf_generator: PDFReportGenerator | None = None,
    ) -> None:
        self.repository = repository
        self.cache = cache or ReportCache()
        self.pdf_generator = pdf_generator or PDFReportGenerator(
            "storage/reports"
        )

    async def generate_report(
        self,
        start_date: datetime,
        end_date: datetime,
    ) -> dict:
        """Generate the complete report for the requested period."""

        if start_date >= end_date:
            raise InvalidReportPeriodError()

        cache_start = start_date.isoformat()
        cache_end = end_date.isoformat()

        cached_report = await self.cache.get(
            cache_start,
            cache_end,
        )

        if cached_report is not None:
            return cached_report

        total_revenue = await self.repository.get_total_revenue(
            start_date,
            end_date,
        )

        total_orders = await self.repository.get_total_orders(
            start_date,
            end_date,
        )

        total_customers = await self.repository.get_total_customers(
            start_date,
            end_date,
        )

        monthly_revenue = await self.repository.get_monthly_revenue(
            start_date,
            end_date,
        )

        order_status_breakdown = (
            await self.repository.get_order_status_breakdown(
                start_date,
                end_date,
            )
        )

        top_products = await self.repository.get_top_products(
            start_date,
            end_date,
        )

        top_customers = await self.repository.get_top_customers(
            start_date,
            end_date,
        )

        report = {
            "start_date": start_date,
            "end_date": end_date,
            "total_revenue": Decimal(total_revenue),
            "total_orders": total_orders,
            "total_customers": total_customers,
            "monthly_revenue": monthly_revenue,
            "order_status_breakdown": order_status_breakdown,
            "top_products": top_products,
            "top_customers": top_customers,
        }

        await self.cache.set(
            cache_start,
            cache_end,
            report,
        )

        return report

    async def generate_pdf_report(
        self,
        start_date: datetime,
        end_date: datetime,
    ):
        """Generate and persist a PDF report for the requested period."""

        report = await self.generate_report(
            start_date=start_date,
            end_date=end_date,
        )

        return self.pdf_generator.generate(report)