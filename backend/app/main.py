"""FastAPI application."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from app.db.config import get_db
from app.db.utils import create_tables
from app.db.init_db import init_db
from app.api.problems import router as problems_router
from app.api.submissions import router as submissions_router

app = FastAPI(
    title="LeetCode-Style Platform",
    description="Code execution and testing platform",
    version="0.1.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(problems_router)
app.include_router(submissions_router)


@app.on_event("startup")
def startup():
    """Initialize database on startup."""
    create_tables()
    db = next(get_db())
    try:
        init_db(db)
    finally:
        db.close()


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "ok"}
