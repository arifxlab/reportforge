import json

from datetime import datetime
from decimal import Decimal

from app.core.redis import redis_client
from app.schemas.report import ReportResponse


class ReportCache:
    """Redis cache for generated report data."""

    PREFIX = "report"

    def __init__(self) -> None:
        self.redis = redis_client

    def _build_key(
        self,
        start_date: str,
        end_date: str,
    ) -> str:
        return f"{self.PREFIX}:{start_date}:{end_date}"

    async def get(
        self,
        start_date: str,
        end_date: str,
    ) -> dict | None:
        key = self._build_key(
            start_date,
            end_date,
        )

        cached = await self.redis.get(key)

        if cached is None:
            return None

        if isinstance(cached, bytes):
            cached = cached.decode("utf-8")

        payload = json.loads(cached)

        report = ReportResponse.model_validate(payload)

        return report.model_dump()

    async def set(
        self,
        start_date: str,
        end_date: str,
        report: dict,
        ttl: int = 300,
    ) -> None:
        key = self._build_key(
            start_date,
            end_date,
        )

        validated_report = ReportResponse.model_validate(report)

        payload = validated_report.model_dump(mode="json")

        await self.redis.set(
            key,
            json.dumps(payload),
            ex=ttl,
        )

    async def delete(
        self,
        start_date: str,
        end_date: str,
    ) -> None:
        key = self._build_key(
            start_date,
            end_date,
        )

        await self.redis.delete(key)