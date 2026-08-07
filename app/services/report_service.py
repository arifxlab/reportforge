from datetime import datetime
from decimal import Decimal

from app.repositories.report_repository import ReportRepository
from app.reports.pdf_generator import PDFReportGenerator


class ReportService:
    """Business orchestration for generating reporting data."""

    def __init__(
        self,
        repository: ReportRepository,
        pdf_generator: PDFReportGenerator,
    ) -> None:
        self.repository = repository
        self.pdf_generator = pdf_generator

    async def generate_report(
        self,
        start_date: datetime,
        end_date: datetime,
    ) -> dict:

        if start_date >= end_date:
            raise ValueError(
                "start_date must be earlier than end_date"
            )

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

        return {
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


    async def generate_pdf_report(
        self,
        start_date: datetime,
        end_date: datetime,
    ):
        report_data = await self.generate_report(
            start_date,
            end_date,
        )

        file_path = self.pdf_generator.generate(
            report_data
        )

        return {
            "file_name": file_path.name,
            "path": str(file_path),
        }