"""Submission routes."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.config import get_db
from app.schemas import SubmissionCreate, SubmissionResponse, SubmissionDetailResponse
from app.services.submission_service import submit_code, get_submission

router = APIRouter(prefix="/submissions", tags=["submissions"])


@router.post("", response_model=SubmissionResponse)
def create_submission(
    submission: SubmissionCreate,
    db: Session = Depends(get_db),
):
    """Submit code for a problem."""
    try:
        result = submit_code(db, submission.problem_id, submission.code)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{submission_id}", response_model=SubmissionDetailResponse)
def get_submission_status(
    submission_id: int,
    db: Session = Depends(get_db),
):
    """Get submission status and results."""
    submission = get_submission(db, submission_id)
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")

    # Calculate passed/total counts
    passed_count = 0
    total_count = len(submission.results) if submission.results else 0
    if submission.results:
        passed_count = sum(1 for r in submission.results if r.get("passed"))

    return {
        "id": submission.id,
        "problem_id": submission.problem_id,
        "status": submission.status.value,
        "execution_time_ms": submission.execution_time_ms,
        "error_message": submission.error_message,
        "results": submission.results,
        "passed_count": passed_count,
        "total_count": total_count,
        "created_at": submission.created_at,
        "completed_at": submission.completed_at,
    }
