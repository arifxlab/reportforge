from datetime import datetime
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Customer, Order, OrderItem, Product


class ReportRepository:
    """Read-only database queries used by the reporting pipeline."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_total_revenue(
        self,
        start_date: datetime,
        end_date: datetime,
    ) -> Decimal:
        """Return total revenue for the requested reporting period."""

        statement = (
            select(
                func.coalesce(
                    func.sum(Order.total_amount),
                    0,
                )
            )
            .where(
                Order.created_at >= start_date,
                Order.created_at < end_date,
                Order.status != "cancelled",
            )
        )

        result = await self.session.execute(statement)

        return Decimal(result.scalar_one())

    async def get_total_orders(
        self,
        start_date: datetime,
        end_date: datetime,
    ) -> int:
        """Return the number of non-cancelled orders."""

        statement = (
            select(
                func.count(Order.id),
            )
            .where(
                Order.created_at >= start_date,
                Order.created_at < end_date,
                Order.status != "cancelled",
            )
        )

        result = await self.session.execute(statement)

        return int(result.scalar_one())

    async def get_total_customers(
        self,
        start_date: datetime,
        end_date: datetime,
    ) -> int:
        """Return the number of distinct customers with orders."""

        statement = (
            select(
                func.count(
                    func.distinct(Order.customer_id),
                )
            )
            .where(
                Order.created_at >= start_date,
                Order.created_at < end_date,
            )
        )

        result = await self.session.execute(statement)

        return int(result.scalar_one())

    async def get_monthly_revenue(
        self,
        start_date: datetime,
        end_date: datetime,
    ) -> list[dict]:
        """Return revenue aggregated by calendar month."""

        month_expression = func.date_trunc(
            "month",
            Order.created_at,
        ).label("month")

        statement = (
            select(
                month_expression,
                func.coalesce(
                    func.sum(Order.total_amount),
                    0,
                ).label("revenue"),
            )
            .where(
                Order.created_at >= start_date,
                Order.created_at < end_date,
                Order.status != "cancelled",
            )
            .group_by(month_expression)
            .order_by(month_expression)
        )

        result = await self.session.execute(statement)

        return [
            {
                "month": row.month,
                "revenue": Decimal(row.revenue),
            }
            for row in result.all()
        ]

    async def get_order_status_breakdown(
        self,
        start_date: datetime,
        end_date: datetime,
    ) -> list[dict]:
        """Return order counts grouped by order status."""

        statement = (
            select(
                Order.status,
                func.count(Order.id).label("count"),
            )
            .where(
                Order.created_at >= start_date,
                Order.created_at < end_date,
            )
            .group_by(Order.status)
            .order_by(Order.status)
        )

        result = await self.session.execute(statement)

        return [
            {
                "status": row.status,
                "count": int(row.count),
            }
            for row in result.all()
        ]

    async def get_top_products(
        self,
        start_date: datetime,
        end_date: datetime,
        limit: int = 5,
    ) -> list[dict]:
        """Return the highest-revenue products for the period."""

        revenue_expression = func.sum(
            OrderItem.quantity * OrderItem.unit_price
        ).label("revenue")

        quantity_expression = func.sum(
            OrderItem.quantity
        ).label("quantity")

        statement = (
            select(
                Product.id,
                Product.name,
                quantity_expression,
                revenue_expression,
            )
            .join(
                OrderItem,
                OrderItem.product_id == Product.id,
            )
            .join(
                Order,
                Order.id == OrderItem.order_id,
            )
            .where(
                Order.created_at >= start_date,
                Order.created_at < end_date,
                Order.status != "cancelled",
            )
            .group_by(
                Product.id,
                Product.name,
            )
            .order_by(
                revenue_expression.desc(),
            )
            .limit(limit)
        )

        result = await self.session.execute(statement)

        return [
            {
                "product_id": row.id,
                "product_name": row.name,
                "quantity": int(row.quantity),
                "revenue": Decimal(row.revenue),
            }
            for row in result.all()
        ]

    async def get_top_customers(
        self,
        start_date: datetime,
        end_date: datetime,
        limit: int = 5,
    ) -> list[dict]:
        """Return the customers generating the most revenue."""

        revenue_expression = func.sum(
            Order.total_amount
        ).label("revenue")

        statement = (
            select(
                Customer.id,
                Customer.name,
                revenue_expression,
            )
            .join(
                Order,
                Order.customer_id == Customer.id,
            )
            .where(
                Order.created_at >= start_date,
                Order.created_at < end_date,
                Order.status != "cancelled",
            )
            .group_by(
                Customer.id,
                Customer.name,
            )
            .order_by(
                revenue_expression.desc(),
            )
            .limit(limit)
        )

        result = await self.session.execute(statement)

        return [
            {
                "customer_id": row.id,
                "customer_name": row.name,
                "revenue": Decimal(row.revenue),
            }
            for row in result.all()
        ]