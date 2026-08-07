from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import delete, select

from app.core.database import AsyncSessionLocal
from app.models import Customer, Order, OrderItem, OrderStatus, Product


PRODUCTS = [
    {
        "name": "API Gateway Pro",
        "unit_price": Decimal("149.00"),
    },
    {
        "name": "Cloud Sync",
        "unit_price": Decimal("89.00"),
    },
    {
        "name": "Analytics Suite",
        "unit_price": Decimal("199.00"),
    },
    {
        "name": "Team Workspace",
        "unit_price": Decimal("59.00"),
    },
    {
        "name": "AI Assistant",
        "unit_price": Decimal("129.00"),
    },
]

CUSTOMERS = [
    {
        "name": "Apex Systems",
        "email": "apex@example.com",
    },
    {
        "name": "Nova Technologies",
        "email": "nova@example.com",
    },
    {
        "name": "Vertex Labs",
        "email": "vertex@example.com",
    },
    {
        "name": "Orbit Solutions",
        "email": "orbit@example.com",
    },
    {
        "name": "Nexus Digital",
        "email": "nexus@example.com",
    },
    {
        "name": "Summit Software",
        "email": "summit@example.com",
    },
    {
        "name": "BluePeak Systems",
        "email": "bluepeak@example.com",
    },
    {
        "name": "Quantum Works",
        "email": "quantum@example.com",
    },
]


ORDERS = [
    {
        "customer_email": "apex@example.com",
        "status": OrderStatus.PAID,
        "created_at": datetime(2026, 1, 15, 10, 30, tzinfo=timezone.utc),
        "items": [
            {"product_name": "API Gateway Pro", "quantity": 2},
            {"product_name": "Cloud Sync", "quantity": 3},
        ],
    },
    {
        "customer_email": "nova@example.com",
        "status": OrderStatus.PAID,
        "created_at": datetime(2026, 1, 28, 14, 15, tzinfo=timezone.utc),
        "items": [
            {"product_name": "Analytics Suite", "quantity": 1},
            {"product_name": "Team Workspace", "quantity": 5},
        ],
    },
    {
        "customer_email": "vertex@example.com",
        "status": OrderStatus.SHIPPED,
        "created_at": datetime(2026, 2, 10, 9, 45, tzinfo=timezone.utc),
        "items": [
            {"product_name": "AI Assistant", "quantity": 4},
            {"product_name": "Cloud Sync", "quantity": 2},
        ],
    },
    {
        "customer_email": "orbit@example.com",
        "status": OrderStatus.PAID,
        "created_at": datetime(2026, 2, 22, 16, 20, tzinfo=timezone.utc),
        "items": [
            {"product_name": "API Gateway Pro", "quantity": 1},
            {"product_name": "Analytics Suite", "quantity": 2},
        ],
    },
    {
        "customer_email": "nexus@example.com",
        "status": OrderStatus.CANCELLED,
        "created_at": datetime(2026, 3, 5, 11, 10, tzinfo=timezone.utc),
        "items": [
            {"product_name": "Team Workspace", "quantity": 10},
        ],
    },
    {
        "customer_email": "summit@example.com",
        "status": OrderStatus.PAID,
        "created_at": datetime(2026, 3, 18, 13, 40, tzinfo=timezone.utc),
        "items": [
            {"product_name": "AI Assistant", "quantity": 2},
            {"product_name": "Analytics Suite", "quantity": 1},
        ],
    },
    {
        "customer_email": "bluepeak@example.com",
        "status": OrderStatus.SHIPPED,
        "created_at": datetime(2026, 4, 7, 8, 50, tzinfo=timezone.utc),
        "items": [
            {"product_name": "Cloud Sync", "quantity": 6},
            {"product_name": "Team Workspace", "quantity": 4},
        ],
    },
    {
        "customer_email": "quantum@example.com",
        "status": OrderStatus.PAID,
        "created_at": datetime(2026, 4, 21, 15, 5, tzinfo=timezone.utc),
        "items": [
            {"product_name": "API Gateway Pro", "quantity": 3},
            {"product_name": "AI Assistant", "quantity": 2},
        ],
    },
    {
        "customer_email": "apex@example.com",
        "status": OrderStatus.SHIPPED,
        "created_at": datetime(2026, 5, 9, 10, 0, tzinfo=timezone.utc),
        "items": [
            {"product_name": "Analytics Suite", "quantity": 3},
            {"product_name": "Cloud Sync", "quantity": 4},
        ],
    },
    {
        "customer_email": "nova@example.com",
        "status": OrderStatus.PAID,
        "created_at": datetime(2026, 5, 24, 12, 25, tzinfo=timezone.utc),
        "items": [
            {"product_name": "Team Workspace", "quantity": 8},
            {"product_name": "AI Assistant", "quantity": 1},
        ],
    },
    {
        "customer_email": "vertex@example.com",
        "status": OrderStatus.PAID,
        "created_at": datetime(2026, 6, 11, 9, 20, tzinfo=timezone.utc),
        "items": [
            {"product_name": "API Gateway Pro", "quantity": 2},
            {"product_name": "AI Assistant", "quantity": 3},
        ],
    },
    {
        "customer_email": "orbit@example.com",
        "status": OrderStatus.SHIPPED,
        "created_at": datetime(2026, 6, 26, 17, 35, tzinfo=timezone.utc),
        "items": [
            {"product_name": "Analytics Suite", "quantity": 2},
            {"product_name": "Team Workspace", "quantity": 6},
        ],
    },
    {
        "customer_email": "summit@example.com",
        "status": OrderStatus.PAID,
        "created_at": datetime(2026, 7, 8, 11, 45, tzinfo=timezone.utc),
        "items": [
            {"product_name": "Cloud Sync", "quantity": 5},
            {"product_name": "AI Assistant", "quantity": 2},
        ],
    },
    {
        "customer_email": "bluepeak@example.com",
        "status": OrderStatus.PAID,
        "created_at": datetime(2026, 7, 19, 14, 10, tzinfo=timezone.utc),
        "items": [
            {"product_name": "API Gateway Pro", "quantity": 1},
            {"product_name": "Team Workspace", "quantity": 10},
        ],
    },
]


async def clear_existing_data() -> None:
    async with AsyncSessionLocal() as session:
        await session.execute(delete(OrderItem))
        await session.execute(delete(Order))
        await session.execute(delete(Product))
        await session.execute(delete(Customer))
        await session.commit()


async def seed_products() -> dict[str, Product]:
    async with AsyncSessionLocal() as session:
        products = [
            Product(
                name=data["name"],
                unit_price=data["unit_price"],
            )
            for data in PRODUCTS
        ]

        session.add_all(products)
        await session.commit()

        for product in products:
            await session.refresh(product)

        return {product.name: product for product in products}


async def seed_customers() -> dict[str, Customer]:
    async with AsyncSessionLocal() as session:
        customers = [
            Customer(
                name=data["name"],
                email=data["email"],
            )
            for data in CUSTOMERS
        ]

        session.add_all(customers)
        await session.commit()

        for customer in customers:
            await session.refresh(customer)

        return {customer.email: customer for customer in customers}


async def seed_orders(
    customers: dict[str, Customer],
    products: dict[str, Product],
) -> None:
    async with AsyncSessionLocal() as session:
        for order_data in ORDERS:
            customer = customers[order_data["customer_email"]]

            order_items = []

            total_amount = Decimal("0.00")

            for item_data in order_data["items"]:
                product = products[item_data["product_name"]]

                quantity = item_data["quantity"]
                unit_price = product.unit_price

                total_amount += unit_price * quantity

                order_items.append(
                    OrderItem(
                        product_id=product.id,
                        quantity=quantity,
                        unit_price=unit_price,
                    )
                )

            order = Order(
                customer_id=customer.id,
                status=order_data["status"],
                total_amount=total_amount,
                created_at=order_data["created_at"],
                items=order_items,
            )

            session.add(order)

        await session.commit()


async def verify_seed() -> None:
    async with AsyncSessionLocal() as session:
        customer_count = len(
            (
                await session.execute(
                    select(Customer.id)
                )
            ).all()
        )

        product_count = len(
            (
                await session.execute(
                    select(Product.id)
                )
            ).all()
        )

        order_count = len(
            (
                await session.execute(
                    select(Order.id)
                )
            ).all()
        )

        order_item_count = len(
            (
                await session.execute(
                    select(OrderItem.id)
                )
            ).all()
        )

        print(f"Customers: {customer_count}")
        print(f"Products: {product_count}")
        print(f"Orders: {order_count}")
        print(f"Order items: {order_item_count}")


async def main() -> None:
    print("Clearing existing data...")
    await clear_existing_data()

    print("Seeding products...")
    products = await seed_products()

    print("Seeding customers...")
    customers = await seed_customers()

    print("Seeding orders...")
    await seed_orders(
        customers=customers,
        products=products,
    )

    print("Verifying seed...")
    await verify_seed()

    print("Database seed completed successfully.")


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())