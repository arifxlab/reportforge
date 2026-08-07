from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class MonthlyRevenue(BaseModel):
    """Revenue aggregated for a calendar month."""

    month: datetime
    revenue: Decimal


class OrderStatusBreakdown(BaseModel):
    """Number of orders grouped by status."""

    status: str
    count: int


class TopProduct(BaseModel):
    """Product revenue ranking."""

    product_id: int
    product_name: str
    quantity: int
    revenue: Decimal


class TopCustomer(BaseModel):
    """Customer revenue ranking."""

    customer_id: int
    customer_name: str
    revenue: Decimal


class ReportResponse(BaseModel):
    """Complete reporting response."""

    model_config = ConfigDict(from_attributes=True)

    start_date: datetime
    end_date: datetime
    total_revenue: Decimal
    total_orders: int
    total_customers: int
    monthly_revenue: list[MonthlyRevenue]
    order_status_breakdown: list[OrderStatusBreakdown]
    top_products: list[TopProduct]
    top_customers: list[TopCustomer]