"""
Backend API (FastAPI) — EC2 #2

Sits in the middle of the 3-tier architecture:

    frontend (browser)  ->  THIS backend  ->  PostgreSQL database

The frontend never touches the database directly. It calls these HTTP
endpoints, and the backend performs the actual SQL queries.
"""
import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Load variables from a .env file if present (no-op in production if you
# inject env vars another way, e.g. systemd EnvironmentFile).
load_dotenv()

import db  # noqa: E402  (import after load_dotenv so DB_* vars are available)

app = FastAPI(title="Names API", version="1.0.0")

# --- CORS -------------------------------------------------------------
# The frontend runs on a DIFFERENT host (its own EC2), so the browser
# needs CORS permission to call this API. Set ALLOWED_ORIGINS to the
# frontend's URL(s), comma-separated, e.g.:
#   ALLOWED_ORIGINS=http://<frontend-ec2-public-ip>,http://myapp.com
# Use "*" only for quick testing.
_origins = os.getenv("ALLOWED_ORIGINS", "*")
allow_origins = ["*"] if _origins.strip() == "*" else [
    o.strip() for o in _origins.split(",") if o.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Request/response models -----------------------------------------
class NameIn(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)


# --- Routes -----------------------------------------------------------
@app.get("/health")
def health():
    """Liveness + database connectivity check."""
    try:
        db_ok = db.ping()
    except Exception as exc:  # database unreachable
        raise HTTPException(status_code=503, detail=f"database unavailable: {exc}")
    return {"status": "ok", "database": "ok" if db_ok else "unknown"}


@app.post("/api/names")
def create_name(payload: NameIn):
    """Frontend sends a name here; backend writes it to the database."""
    try:
        row = db.add_name(payload.name.strip())
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    return {"message": "saved", "item": row}


@app.get("/api/names")
def get_names():
    """Frontend's "List" button calls this; backend reads from the database."""
    try:
        rows = db.list_names()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    return {"count": len(rows), "items": rows}


if __name__ == "__main__":
    import uvicorn

    # Bind to 0.0.0.0 so the frontend EC2 can reach it over the network.
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8000")),
        reload=False,
    )
