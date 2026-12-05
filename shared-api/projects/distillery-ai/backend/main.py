"""Distillery concept API. Does not train or serve models."""
import os
import sqlite3
import secrets
import uuid
from datetime import datetime, timezone
from pathlib import Path
from contextlib import closing
from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ConfigDict

app = FastAPI(title="Distillery Concept API", version="0.2.0")
app.add_middleware(CORSMiddleware,
    allow_origins=[s.strip() for s in os.getenv("ALLOWED_ORIGINS",
        "https://nauman-irshad.github.io,http://localhost:8000").split(",") if s.strip()],
    allow_methods=["GET", "POST"], allow_headers=["Authorization", "Content-Type"],
    allow_credentials=False)

class ROI(BaseModel):
    model_config = ConfigDict(allow_inf_nan=False, extra="forbid")
    monthly_requests: int = Field(ge=0, le=10**12)
    cloud_per_thousand: float = Field(ge=0, le=10**6)
    local_monthly: float = Field(ge=0, le=10**12)
    setup_cost: float = Field(ge=0, le=10**12)

class Project(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    name: str = Field(min_length=1, max_length=80)
    task: str = Field(min_length=1, max_length=500)

def authorize(authorization: str = Header(default="")):
    token = os.getenv("PROJECT_API_TOKEN", "")
    if len(token) < 32:
        raise HTTPException(503, "Project registry is not configured")
    if not secrets.compare_digest(authorization.encode(), ("Bearer " + token).encode()):
        raise HTTPException(401, "Invalid project token")

def db():
    path = Path(os.getenv("DATABASE_PATH", "./data/projects.sqlite3"))
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=5)
    conn.row_factory = sqlite3.Row
    conn.execute("CREATE TABLE IF NOT EXISTS projects (id TEXT PRIMARY KEY, name TEXT NOT NULL, task TEXT NOT NULL, status TEXT NOT NULL, created_at TEXT NOT NULL)")
    return conn

@app.get("/health")
def health():
    return {"status": "ok", "service": "distillery-concept", "training_enabled": False}

@app.post("/api/roi")
def roi(data: ROI):
    cloud = data.monthly_requests / 1000 * data.cloud_per_thousand
    savings = cloud - data.local_monthly
    return {"cloud_monthly_usd": round(cloud, 2), "local_monthly_usd": round(data.local_monthly, 2),
            "net_savings_usd": round(savings, 2),
            "payback_months": round(data.setup_cost / savings, 2) if savings > 0 else None,
            "hypothetical": True}

@app.post("/api/projects", status_code=201, dependencies=[Depends(authorize)])
def create_project(data: Project):
    item = {"id": str(uuid.uuid4()), "name": data.name, "task": data.task,
            "status": "draft", "created_at": datetime.now(timezone.utc).isoformat()}
    with closing(db()) as conn, conn:
        conn.execute("INSERT INTO projects VALUES (:id,:name,:task,:status,:created_at)", item)
    return item

@app.get("/api/projects", dependencies=[Depends(authorize)])
def list_projects():
    with closing(db()) as conn:
        rows = conn.execute("SELECT * FROM projects ORDER BY created_at DESC LIMIT 100").fetchall()
        return {"projects": [dict(row) for row in rows]}
