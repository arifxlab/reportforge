import asyncio

from app.services.report_cache import ReportCache


async def main() -> None:
    cache = ReportCache()

    start_date = "2026-01-01T00:00:00+00:00"
    end_date = "2026-08-01T00:00:00+00:00"

    report = {
        "total_revenue": "8665.00",
        "total_orders": 13,
        "total_customers": 8,
    }

    try:
        await cache.delete(
            start_date,
            end_date,
        )

        cached_before = await cache.get(
            start_date,
            end_date,
        )

        print("=== REPORT CACHE SMOKE TEST ===")
        print(f"Before set: {cached_before}")

        await cache.set(
            start_date,
            end_date,
            report,
        )

        cached_after = await cache.get(
            start_date,
            end_date,
        )

        print(f"After set: {cached_after}")

        assert cached_before is None
        assert cached_after == report

        print("Report cache smoke test completed successfully.")

    finally:
        from app.core.redis import redis_client

        await redis_client.aclose()


if __name__ == "__main__":
    asyncio.run(main())