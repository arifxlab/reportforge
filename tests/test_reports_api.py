import pytest


@pytest.mark.asyncio
async def test_report_summary_rejects_invalid_period(client):
    response = await client.get(
        "/reports/summary",
        params={
            "start_date": "2026-08-01T00:00:00Z",
            "end_date": "2026-01-01T00:00:00Z",
        },
    )

    assert response.status_code == 400

    data = response.json()

    assert data["error"] == "INVALID_REPORT_PERIOD"
    assert data["message"] == (
        "start_date must be earlier than end_date"
    )