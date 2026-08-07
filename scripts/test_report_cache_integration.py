import asyncio
from datetime import datetime, timezone
from decimal import Decimal

from app.core.database import AsyncSessionLocal
from app.core.redis import redis_client
from app.repositories.report_repository import ReportRepository
from app.services.report_cache import ReportCache
from app.services.report_service import ReportService


async def main() -> None:
    start_date = datetime(
        2026,
        1,
        1,
        tzinfo=timezone.utc,
    )

    end_date = datetime(
        2026,
        8,
        1,
        tzinfo=timezone.utc,
    )

    cache = ReportCache()

    cache_start = start_date.isoformat()
    cache_end = end_date.isoformat()

    try:
        await cache.delete(
            cache_start,
            cache_end,
        )

        async with AsyncSessionLocal() as session:
            repository = ReportRepository(session)

            service = ReportService(
                repository,
                cache,
            )

            print("=== REPORT CACHE INTEGRATION TEST ===")

            print("\n1. First request — expected CACHE MISS")

            first_report = await service.generate_report(
                start_date,
                end_date,
            )

            print(
                f"First request revenue: "
                f"{first_report['total_revenue']}"
            )

            print("\n2. Second request — expected CACHE HIT")

            second_report = await service.generate_report(
                start_date,
                end_date,
            )

            print(
                f"Second request revenue: "
                f"{second_report['total_revenue']}"
            )

            assert first_report["total_revenue"] == Decimal("8665.00")
            assert second_report["total_revenue"] == Decimal("8665.00")

            assert (
                first_report["total_orders"]
                == second_report["total_orders"]
            )

            assert (
                first_report["total_customers"]
                == second_report["total_customers"]
            )

            assert first_report == second_report

            print("\nCache integration test completed successfully.")

    finally:
        await cache.delete(
            cache_start,
            cache_end,
        )

        await redis_client.aclose()


if __name__ == "__main__":
    asyncio.run(main())