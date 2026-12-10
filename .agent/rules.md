# Engineering Guidelines: Finance Tracker API (FastAPI + PostgreSQL)

## 1. Architectural Philosophy & Layer Separation
- **Strict Layered Architecture:**
  - `app/api/v1/`: HTTP routes, serialization, and deserialization. Zero business logic or complex database queries here.
  - `app/services/`: Domain logic, balance calculations, transaction orchestration, and business rules.
  - `app/models/`: SQLAlchemy 2.0 declarative entities (database table representations).
  - `app/schemas/`: Pydantic v2 validation schemas and DTOs.
  - `app/core/`: Configuration (`pydantic-settings`), database connection, cryptographic security, and middleware.
- **Dependency Injection:** Use FastAPI's `Depends()` to inject database sessions (`Session` / `AsyncSession`) and user authentication (`current_user`).

## 2. Data Modeling & Database Rules
- **Monetary Handling:**
  - NEVER use `Float` or `Real` for account balances or monetary amounts.
  - Always use `Numeric(precision=12, scale=2)` in SQLAlchemy or store amounts in integer cents (`BigInteger`).
- **Identifiers & Timestamps:**
  - Primary keys: `UUIDv4` to prevent enumeration attacks (IDOR) from the frontend.
  - Timestamps: All temporal fields (`created_at`, `updated_at`, `transaction_date`) must be `DateTime(timezone=True)` stored in UTC.
- **Integrity & ACID:**
  - Every transfer or movement affecting account balances must be wrapped in an explicit atomic transaction (`db.begin()`).
  - Mandatory indexes on frequently filtered columns: `user_id`, `created_at`, `category_id`.
  - Mandatory multi-tenant isolation: Every query must explicitly filter by `WHERE model.user_id == current_user.id`.

## 3. Code Standards & Typing (Python / FastAPI)
- **Strict Typing:** Use complete type hints on all function parameters and return types (native Python 3.10+ syntax: `list[T]`, `T | None`).
- **SQLAlchemy 2.0:** Exclusively use modern declarative syntax (`mapped_column` and `Mapped[T]`). Do not use legacy SQLAlchemy 1.4 syntax (`Column(...)`).
- **Pydantic v2:**
  - Separate schemas by operation: `[Entity]Base`, `[Entity]Create`, `[Entity]Update`, `[Entity]Response`.
  - Use `model_config = ConfigDict(from_attributes=True)` to serialize ORM models.
- **Exception Handling:** Never return generic `500` status codes for client errors. Raise `HTTPException` with semantic HTTP status codes (`400 Bad Request`, `401 Unauthorized`, `403 Forbidden`, `404 Not Found`, `422 Unprocessable Entity`).

## 4. Dependency Management
- Exclusively use `uv` to install or remove dependencies (`uv add`, `uv remove`).
- Keep `pyproject.toml` and `uv.lock` synchronized and version-controlled.

## 5. Infrastructure & Local Environment (Docker)
- **Containerized Database:** PostgreSQL must run exclusively via Docker (`docker compose`) to isolate data and avoid direct installations or writes on the host OS.
- **Controlled Persistence:** Use named Docker volumes (`postgres_data`) managed by `docker-compose.yml` and environment variables loaded from `.env`.

## 6. Workflow & Learning Methodology (Backend Mentorship for Frontend Developer)
- **Guided Implementation (One File at a Time):** By default, the agent provides the code for **one file at a time**, explaining step-by-step **what it does** and **why**, so the developer can write and implement it themselves (unless the developer explicitly asks the agent to apply the change directly).
- **ORM $\leftrightarrow$ SQL Translation in Every Service:** Whenever explaining or writing ORM code (SQLAlchemy 2.0) in `app/services/`, always show its exact **PostgreSQL SQL equivalent** (`SELECT`, `INSERT`, `UPDATE`, `DELETE`, `BEGIN/COMMIT`) alongside it so the developer connects Python ORM code with the SQL output printed in the console (`echo=True`).
- **Frontend Mental Bridge:** Relate new backend concepts to familiar frontend equivalents (TypeScript interfaces, Zod schemas, React Custom Hooks, Context) whenever helpful for comprehension.
- **Interactive Documentation:** Use **Scalar** (`/scalar` via `scalar-fastapi`) as the primary API documentation and testing interface, and document semantic error status codes (`responses={...}`) in router decorators.
