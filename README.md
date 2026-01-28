# Multi-Tenant Invoice Reconciliation API

## Overview

A multi-tenant system for managing invoices, bank transactions, and performing reconciliation. Built with **FastAPI**, **SQLAlchemy**, and **Strawberry GraphQL**.

## Key Design Decisions

1.  **Multi-Tenancy**: Implemented at the database level via `tenant_id` columns on all major tables. API endpoints are scoped by `tenant_id` in the URL path to ensure isolation.
2.  **Idempotency**: The Bank Transaction Import endpoint utilizes an `Idempotency-Key` header and an `IdempotencyRecord` table to prevent duplicate processing of the same request, adhering to distributed system best practices.
3.  **Reconciliation Logic**: A deterministic heuristic approach is used as the core engine (Exact Amount > Date Proximity > Text Similarity).
4.  **GraphQL & REST**: Both protocols are supported, sharing the same underlying `SessionLocal` and Service layer logic, ensuring consistency.

## Setup & Running

### 1. Installation

Ensure Python 3.13+ is installed.

```bash
pip install -r requirements.txt
# OR if using the provided pyproject.toml directly with uv/pip
pip install .
```

### 2. Run the Server

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`.

### 3. Documentation

- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **GraphQL GraphiQL**: [http://localhost:8000/graphql](http://localhost:8000/graphql)

## Testing

Run the pytest suite to verify functionality:

```bash
pytest
```

## Reconciliation Scoring

The system calculates a score (0-100+) based on:

- **Exact Amount**: +50 points
- **Date Match (+/- 3 days)**: +30 points
- **Description Similarity**: +20 points

Matches with sufficient scores are generated as "Proposed" candidates for user confirmation.
