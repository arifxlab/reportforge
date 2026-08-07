import asyncio
from datetime import datetime, timezone

from app.core.database import AsyncSessionLocal
from app.repositories.report_repository import ReportRepository
from app.services.report_service import ReportService


async def main() -> None:
    start_date = datetime(2026, 1, 1, tzinfo=timezone.utc)
    end_date = datetime(2026, 8, 1, tzinfo=timezone.utc)

    async with AsyncSessionLocal() as session:
        repository = ReportRepository(session)
        service = ReportService(repository)

        report = await service.generate_report(
            start_date=start_date,
            end_date=end_date,
        )

        print("\n=== REPORT SCHEMA SMOKE TEST ===\n")

        print(f"Report type: {type(report).__name__}")
        print(f"Total revenue: {report.total_revenue}")
        print(f"Total orders: {report.total_orders}")
        print(f"Total customers: {report.total_customers}")

        print("\nSerialized JSON:")
        print(report.model_dump_json(indent=2))

        print("\nReport schema smoke test completed successfully.")


if __name__ == "__main__":
    asyncio.run(main())