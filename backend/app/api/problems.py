"""Problem routes."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.config import get_db
from app.models import Problem, TestCase
from app.schemas import ProblemResponse, ProblemDetailResponse

router = APIRouter(prefix="/problems", tags=["problems"])


@router.get("", response_model=list[ProblemResponse])
def list_problems(db: Session = Depends(get_db)):
    """Get all problems."""
    problems = db.query(Problem).all()
    return problems


@router.get("/{problem_id}", response_model=ProblemDetailResponse)
def get_problem(problem_id: int, db: Session = Depends(get_db)):
    """Get problem details with visible test cases."""
    problem = db.query(Problem).filter(Problem.id == problem_id).first()
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")

    # Get only visible test cases
    test_cases = (
        db.query(TestCase)
        .filter(TestCase.problem_id == problem_id, TestCase.visible == True)
        .all()
    )

    return {
        "id": problem.id,
        "title": problem.title,
        "description": problem.description,
        "difficulty": problem.difficulty.value,
        "category": problem.category,
        "test_cases": [
            {
                "id": tc.id,
                "input_data": tc.input_data,
                "expected_output": tc.expected_output,
            }
            for tc in test_cases
        ],
    }
