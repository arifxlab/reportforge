# ReportForge

**ReportForge** is an asynchronous backend reporting service built with **FastAPI, PostgreSQL, SQLAlchemy, Redis, and ReportLab**.

It provides a structured reporting pipeline for analyzing order data, generating business summaries, caching expensive report queries, and producing PDF reports through a REST API.

The project was designed around backend engineering principles such as layered architecture, asynchronous database access, service/repository separation, schema validation, caching, centralized error handling, database migrations, and automated testing.

---

## Features

* Asynchronous FastAPI REST API
* PostgreSQL-backed reporting
* SQLAlchemy 2.x async database access
* Repository/service architectural separation
* Revenue and order analytics
* Monthly revenue aggregation
* Order-status breakdown
* Top-performing products
* Top customers by revenue
* Redis report caching
* Configurable cache TTL
* PDF report generation with ReportLab
* Persistent local report storage
* Pydantic response schemas
* Centralized report-generation error handling
* OpenAPI / Swagger documentation
* Alembic database migrations
* Dockerized PostgreSQL and Redis infrastructure
* Integration and API testing with pytest

---

## Architecture

ReportForge follows a layered backend architecture:

```text
                         ┌──────────────────────────┐
                         │        REST API          │
                         │        FastAPI           │
                         └────────────┬─────────────┘
                                      │
                                      ▼
                         ┌──────────────────────────┐
                         │      Service Layer       │
                         │     ReportService        │
                         └────────────┬─────────────┘
                                      │
                         ┌────────────┴─────────────┐
                         │                          │
                         ▼                          ▼
              ┌────────────────────┐    ┌────────────────────┐
              │  ReportRepository  │    │    ReportCache     │
              │                    │    │      Redis         │
              └─────────┬──────────┘    └────────────────────┘
                        │
                        ▼
              ┌────────────────────┐
              │    PostgreSQL      │
              │                    │
              │ customers          │
              │ products           │
              │ orders             │
              │ order_items        │
              └────────────────────┘

                         │
                         │ PDF generation
                         ▼
              ┌────────────────────┐
              │ PDFReportGenerator │
              │     ReportLab      │
              └─────────┬──────────┘
                        │
                        ▼
              ┌────────────────────┐
              │ storage/reports/   │
              │ Generated PDFs     │
              └────────────────────┘
```

### Request Flow

```text
HTTP Request
     │
     ▼
FastAPI Route
     │
     ▼
ReportService
     │
     ├──────────────► Redis Cache
     │                    │
     │                Cache HIT
     │                    │
     │                    ▼
     │              Cached Report
     │
     │ Cache MISS
     ▼
ReportRepository
     │
     ▼
PostgreSQL
     │
     ▼
ReportService
     │
     ├──────────────► Redis
     │                  │
     │                  ▼
     │             Store Result
     │
     ▼
API Response / PDF Generation
```

The architecture separates HTTP handling, business logic, data access, caching, and report generation into independent responsibilities.

This makes the system easier to test, maintain, and extend.

---

## Tech Stack

| Layer             | Technology              |
| ----------------- | ----------------------- |
| API               | FastAPI                 |
| Language          | Python 3.11             |
| Database          | PostgreSQL 17           |
| ORM               | SQLAlchemy 2.x          |
| Database Driver   | asyncpg                 |
| Validation        | Pydantic 2              |
| Cache             | Redis 8                 |
| PDF Generation    | ReportLab               |
| Migrations        | Alembic                 |
| Testing           | pytest / pytest-asyncio |
| Infrastructure    | Docker Compose          |
| API Documentation | OpenAPI / Swagger       |

---

## Project Structure

```text
reportforge/
│
├── app/
│   ├── api/
│   │   └── routes/
│   │       └── reports.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── exceptions.py
│   │   └── redis.py
│   │
│   ├── models/
│   │   ├── customer.py
│   │   ├── order.py
│   │   ├── order_item.py
│   │   └── product.py
│   │
│   ├── reports/
│   │   └── pdf_generator.py
│   │
│   ├── repositories/
│   │   └── report_repository.py
│   │
│   ├── schemas/
│   │   └── report.py
│   │
│   ├── services/
│   │   ├── report_cache.py
│   │   └── report_service.py
│   │
│   └── main.py
│
├── alembic/
│   └── versions/
│
├── scripts/
│   ├── seed.py
│   └── test/
│
├── storage/
│   └── reports/
│
├── tests/
│   ├── conftest.py
│   └── test_reports_api.py
│
├── docker-compose.yml
├── alembic.ini
├── pytest.ini
├── requirements.txt
├── .env.example
└── README.md
```

---

## Reporting Capabilities

ReportForge generates reporting information for a requested date range.

The generated report contains:

* Total revenue
* Total orders
* Total customers
* Monthly revenue
* Order-status breakdown
* Top products
* Top customers

Cancelled orders are excluded from revenue and order calculations where applicable.

---

## API

### `GET /reports/summary`

Generates a reporting summary for a requested period.

#### Query Parameters

| Parameter    | Type              | Required |
| ------------ | ----------------- | -------- |
| `start_date` | ISO 8601 datetime | Yes      |
| `end_date`   | ISO 8601 datetime | Yes      |

#### Example

```http
GET /reports/summary?start_date=2026-01-01T00:00:00Z&end_date=2026-08-01T00:00:00Z
```

#### Example Response

```json
{
  "start_date": "2026-01-01T00:00:00Z",
  "end_date": "2026-08-01T00:00:00Z",
  "total_revenue": "8665.00",
  "total_orders": 20,
  "total_customers": 10,
  "monthly_revenue": [],
  "order_status_breakdown": [],
  "top_products": [],
  "top_customers": []
}
```

The exact result depends on the data available in PostgreSQL.

---

### `GET /reports/generate`

Generates a PDF report for the requested period.

#### Query Parameters

| Parameter    | Type              | Required |
| ------------ | ----------------- | -------- |
| `start_date` | ISO 8601 datetime | Yes      |
| `end_date`   | ISO 8601 datetime | Yes      |

#### Example

```http
GET /reports/generate?start_date=2026-01-01T00:00:00Z&end_date=2026-08-01T00:00:00Z
```

Generated reports are stored under:

```text
storage/reports/
```

Generated PDF files are excluded from version control.

---

## Redis Caching

Report generation performs multiple PostgreSQL aggregation queries.

To avoid repeatedly executing the same expensive reporting queries, ReportForge uses Redis as a report cache.

The cache key is derived from the requested reporting period:

```text
report:<start_date>:<end_date>
```

The default cache TTL is **300 seconds**.

### Cache Flow

```text
Request
   │
   ▼
Check Redis
   │
   ├── HIT ──────► Return cached report
   │
   └── MISS
          │
          ▼
      PostgreSQL
          │
          ▼
      Generate report
          │
          ▼
      Store in Redis
          │
          ▼
      Return report
```

The cache integration test verifies that:

1. The first request generates the report from PostgreSQL.
2. The generated result is stored in Redis.
3. The second request retrieves the cached result.
4. Decimal values remain correctly serialized and deserialized.
5. Redis cleanup is performed after the test.

---

## PDF Generation

PDF reports are generated using **ReportLab**.

The PDF generation layer is isolated from the API and reporting repository, allowing report formatting to evolve independently from database query logic.

Generated files are written to:

```text
storage/reports/
```

The storage directory contains a `.gitkeep` file so the directory remains available in the repository while generated PDF artifacts remain ignored by Git.

---

## Database

ReportForge uses PostgreSQL with SQLAlchemy's asynchronous API.

The reporting data model contains:

```text
customers
    │
    └── orders
          │
          └── order_items
                 │
                 └── products
```

Database schema changes are managed using Alembic migrations.

Example migration command:

```powershell
alembic upgrade head
```

---

## Configuration

Configuration is loaded using Pydantic Settings.

Create a local `.env` file based on `.env.example`.

Example configuration:

```env
DATABASE_URL=postgresql+asyncpg://reportforge:reportforge@localhost:5432/reportforge
REDIS_URL=redis://localhost:6379/0
```

Environment-specific configuration is kept outside the source code.

The `.env` file is excluded from Git.

---

## Running the Infrastructure

Start PostgreSQL and Redis with Docker Compose:

```powershell
docker compose up -d
```

Check running containers:

```powershell
docker compose ps
```

The application expects:

```text
PostgreSQL → localhost:5432
Redis      → localhost:6379
```

Stop the infrastructure with:

```powershell
docker compose down
```

---

## Installation

Create and activate a Python virtual environment:

```powershell
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Run database migrations:

```powershell
alembic upgrade head
```

---

## Seed Data

The project includes a seed script for populating the reporting database.

Run:

```powershell
python -m scripts.seed
```

---

## Running the API

Start the FastAPI application with Uvicorn:

```powershell
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Interactive Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

OpenAPI schema:

```text
http://127.0.0.1:8000/openapi.json
```

---

## Testing

ReportForge uses pytest and pytest-asyncio for automated testing.

Run the complete test suite:

```powershell
pytest -v
```

Run the API tests:

```powershell
pytest tests/test_reports_api.py -v
```

The project also contains integration scripts for testing individual backend components such as:

* Redis connectivity
* Repository queries
* Report service
* PDF generation
* Report caching

Example:

```powershell
python -m scripts.test_report_cache_integration
```

---

## Validation

The project was validated through:

* Python compilation checks
* API import checks
* FastAPI route verification
* PostgreSQL reporting queries
* Redis cache integration testing
* PDF generation testing
* API endpoint testing
* Full pytest execution
* Docker infrastructure validation

Example compilation check:

```powershell
python -m compileall app
```

---

## Error Handling

ReportForge uses a centralized application exception for report-generation failures:

```text
ReportGenerationError
```

FastAPI converts this exception into a structured HTTP 500 response:

```json
{
  "error": "REPORT_GENERATION_FAILED",
  "message": "Report generation failed."
}
```

This keeps error handling consistent across the API layer.

---

## Design Principles

The project focuses on several backend engineering principles:

### Separation of Concerns

API routes handle HTTP concerns while services handle business logic and repositories handle database access.

### Asynchronous I/O

Database and Redis operations use asynchronous APIs to avoid blocking the application during I/O operations.

### Dependency Injection

FastAPI dependencies provide database sessions and service instances to route handlers.

### Caching

Redis reduces repeated database work for identical reporting periods.

### Schema Validation

Pydantic models provide structured validation and serialization of API responses.

### Configuration Management

Environment-based configuration keeps infrastructure settings outside application code.

### Testability

The layered architecture allows repositories, services, caching, PDF generation, and API behavior to be tested independently.

---

## Current API Endpoints

| Method | Endpoint            | Purpose                    |
| ------ | ------------------- | -------------------------- |
| GET    | `/reports/summary`  | Generate reporting summary |
| GET    | `/reports/generate` | Generate PDF report        |
| GET    | `/docs`             | Swagger API documentation  |
| GET    | `/redoc`            | ReDoc API documentation    |
| GET    | `/openapi.json`     | OpenAPI specification      |

---

## Project Status

ReportForge currently includes:

* PostgreSQL database
* Async SQLAlchemy repository layer
* Report service/business layer
* Pydantic report schemas
* FastAPI REST API
* Report summary endpoint
* PDF generation endpoint
* ReportLab PDF generation
* Local PDF storage
* Redis caching
* Cache integration testing
* Centralized error handling
* HTTP validation handling
* API testing
* Full pytest suite
* Alembic migrations
* Docker PostgreSQL and Redis infrastructure
* Swagger/OpenAPI documentation

---

## Purpose

ReportForge was built as a backend engineering project focused on designing a realistic reporting system rather than a single-purpose CRUD application.

The project demonstrates how a backend service can combine:

```text
API Design
    +
Business Logic
    +
Database Aggregation
    +
Caching
    +
PDF Generation
    +
Error Handling
    +
Automated Testing
    +
Containerized Infrastructure
```

into a maintainable backend system.

---

## License

This project is intended for educational and portfolio purposes.

```
```
