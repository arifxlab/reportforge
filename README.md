# ReportForge

**Sales reporting API with Redis caching and PDF export.**

ReportForge turns raw order data into a business summary for any date range: revenue, monthly trend, order status, top products and top customers. Results are cached in Redis and can be saved as a PDF.

**Stack:** Python 3.11 · FastAPI · PostgreSQL 17 · SQLAlchemy 2 (async) · Alembic · Redis · ReportLab · Docker Compose

## Architecture

```mermaid
flowchart LR
    C["Client"] --> API["FastAPI routes"] --> S["ReportService"]
    S <-->|"cached for 5 minutes"| R[("Redis")]
    S -->|"on cache miss"| Repo["ReportRepository<br/>SQL aggregations"] --> DB[("PostgreSQL")]
    S --> PDF["PDFReportGenerator"] --> F["storage/reports/"]
```

- **Aggregation happens in SQL**, not in Python, so only results leave the database.
- **Cancelled orders are excluded** from revenue but still counted in the status breakdown.
- **Money uses `Decimal`** from the database to the JSON response.
- **Cached payloads are validated** against the response schema on both write and read.

## API

| Method | Route | Returns |
|---|---|---|
| `GET` | `/reports/summary` | The full report as JSON |
| `GET` | `/reports/generate` | Writes a PDF on the server and returns its path |

Both take `start_date` and `end_date` in ISO 8601 format. If the start is not before the end, the API returns `400 INVALID_REPORT_PERIOD`.

```bash
curl "http://127.0.0.1:8000/reports/summary?start_date=2026-01-01T00:00:00Z&end_date=2026-08-01T00:00:00Z"
```

Shortened response using the seed data:

```json
{
  "total_revenue": "8665.00",
  "total_orders": 13,
  "total_customers": 8,
  "monthly_revenue": [{"month": "2026-01-01T00:00:00Z", "revenue": "1059.00"}],
  "order_status_breakdown": [{"status": "paid", "count": 9}],
  "top_products": [{"product_name": "Team Workspace", "quantity": 33, "revenue": "1947.00"}]
}
```

## Run it locally

You need Python 3.11 and Docker.

```bash
git clone https://github.com/arifxlab/reportforge.git
cd reportforge

python -m venv .venv
source .venv/bin/activate          # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

cp .env.example .env
docker compose up -d
alembic upgrade head
python -m scripts.seed             # deletes existing report data, then loads sample orders
uvicorn app.main:app --reload
```

API docs are at <http://127.0.0.1:8000/docs>.

## Tests

Automated coverage is minimal: `pytest` runs one test, which checks that an invalid date range is rejected.

The files in `scripts/` are manual smoke checks. With the database seeded, these run successfully:

```bash
python -m scripts.test_report_repository
python -m scripts.test_report_cache_integration
python -m scripts.test_pdf_generator
python -m scripts.test_redis
```

`test_report_cache.py` and `test_report_service.py` are out of date and fail against the current response format.

Last verified December 2026 in a Linux container: migrations, seeding, both endpoints and the scripts above.

## Limitations

- PDFs are generated during the request and contain the headline totals only.
- `/reports/generate` returns a server path; there is no download endpoint.
- Output always goes to `storage/reports`. The `REPORT_STORAGE_PATH` setting is not used yet.
- There is no authentication.

## License

This project is intended for educational and portfolio purposes.
