from fastapi import Depends, FastAPI
from fastapi.responses import HTMLResponse
from scalar_fastapi import get_scalar_api_reference
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.api.v1.router import api_router
from app.core.database import get_db

app = FastAPI(
    title="Finance Tracker API",
    description="Finance tracking API with layered architecture (FastAPI + PostgreSQL)",
    version="0.1.0",
)


app.include_router(api_router, prefix="/api/v1")


@app.get("/scalar", include_in_schema=False)
def scalar_html() -> HTMLResponse:
    """Render the interactive Scalar API documentation."""
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title=app.title,
    )


@app.get("/health", tags=["Health"])
def health_check(db: Session = Depends(get_db)) -> dict[str, str]:
    """Verify that the server and PostgreSQL connection are active."""
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}
