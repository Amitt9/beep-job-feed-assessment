"""HTTP API for searching the local job feed."""
from pathlib import Path

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

from .feed import load, search

app = FastAPI(title="Beep Job Feed API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[ "https://beep-job-feed-assessment.netlify.app","http://localhost:5173", "http://127.0.0.1:5173"],
     allow_credentials=False,
     allow_methods=["GET"],
)
DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "jobs.json"


@app.get("/jobs")
def get_jobs(
    city: str | None = Query(default=None, description="Filter by city"),
    q: str | None = Query(default=None, description="Search within job titles"),
    fresher_only: bool = Query(default=True, description="Only include fresher-friendly jobs"),
):
    jobs = load(DATA_FILE)
    return search(jobs, city=city, role_contains=q, fresher_only=fresher_only)
