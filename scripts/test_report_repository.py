import asyncio
from datetime import datetime, timezone

from app.core.database import AsyncSessionLocal
from app.repositories.report_repository import ReportRepository


async def main() -> None:
    start_date = datetime(2026, 1, 1, tzinfo=timezone.utc)
    end_date = datetime(2026, 8, 1, tzinfo=timezone.utc)

    async with AsyncSessionLocal() as session:
        repository = ReportRepository(session)

        total_revenue = await repository.get_total_revenue(
            start_date,
            end_date,
        )

        total_orders = await repository.get_total_orders(
            start_date,
            end_date,
        )

        total_customers = await repository.get_total_customers(
            start_date,
            end_date,
        )

        monthly_revenue = await repository.get_monthly_revenue(
            start_date,
            end_date,
        )

        status_breakdown = await repository.get_order_status_breakdown(
            start_date,
            end_date,
        )

        top_products = await repository.get_top_products(
            start_date,
            end_date,
        )

        top_customers = await repository.get_top_customers(
            start_date,
            end_date,
        )

        print("\n=== REPORT REPOSITORY SMOKE TEST ===")

        print(f"\nTotal revenue: {total_revenue}")
        print(f"Total orders: {total_orders}")
        print(f"Total customers: {total_customers}")

        print("\nMonthly revenue:")
        for row in monthly_revenue:
            print(row)

        print("\nOrder status breakdown:")
        for row in status_breakdown:
            print(row)

        print("\nTop products:")
        for row in top_products:
            print(row)

        print("\nTop customers:")
        for row in top_customers:
            print(row)

        print("\nRepository smoke test completed successfully.")


if __name__ == "__main__":
    asyncio.run(main())