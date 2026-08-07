import asyncio

from app.core.redis import redis_client


async def main() -> None:
    try:
        response = await redis_client.ping()

        print("=== REDIS SMOKE TEST ===")
        print(f"Ping response: {response}")
        print("Redis connection successful.")

    finally:
        await redis_client.aclose()


if __name__ == "__main__":
    asyncio.run(main())