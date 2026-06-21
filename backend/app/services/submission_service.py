"""Submission service for handling code execution jobs."""
import os
from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from redis import Redis
from rq import Queue

from app.models import Submission, Problem, TestCase
from app.models.submission import SubmissionStatus
from app.workers.executor import execute_user_code


# Initialize Redis connection
redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
redis_conn = Redis.from_url(redis_url)
queue = Queue(connection=redis_conn)


def submit_code(db: Session, problem_id: int, code: str) -> Submission:
    """
    Create a new submission and enqueue it for execution.

    Args:
        db: Database session
        problem_id: ID of the problem
        code: User-submitted Python code

    Returns:
        Submission object with status 'pending'
    """
    # Validate problem exists
    problem = db.query(Problem).filter(Problem.id == problem_id).first()
    if not problem:
        raise ValueError(f"Problem {problem_id} not found")

    # Validate code is not empty
    if not code or not code.strip():
        raise ValueError("Code cannot be empty")

    # Create submission
    submission = Submission(problem_id=problem_id, code=code, status=SubmissionStatus.PENDING)
    db.add(submission)
    db.commit()
    db.refresh(submission)

    # Enqueue job for async execution
    queue.enqueue(
        execute_submission_job,
        submission_id=submission.id,
        job_id=f"submission-{submission.id}",
    )

    return submission


def execute_submission_job(submission_id: int) -> None:
    """
    RQ job handler for executing a submission.

    This function is called by RQ workers.

    Args:
        submission_id: ID of the submission to execute
    """
    from app.db.config import SessionLocal

    db = SessionLocal()
    try:
        # Fetch submission and problem
        submission = (
            db.query(Submission)
            .filter(Submission.id == submission_id)
            .first()
        )
        if not submission:
            return

        # Fetch test cases
        test_cases = (
            db.query(TestCase)
            .filter(TestCase.problem_id == submission.problem_id)
            .all()
        )

        # Update status to running
        submission.status = SubmissionStatus.RUNNING
        db.commit()

        # Execute code
        test_case_dicts = [
            {
                "id": tc.id,
                "input_data": tc.input_data,
                "expected_output": tc.expected_output,
            }
            for tc in test_cases
        ]

        result = execute_user_code(submission.code, test_case_dicts)

        # Update submission with results
        submission.results = result.test_results
        submission.execution_time_ms = result.execution_time_ms
        submission.completed_at = datetime.utcnow()

        if result.error:
            submission.status = SubmissionStatus.ERROR
            submission.error_message = result.error
        elif result.passed:
            submission.status = SubmissionStatus.PASSED
        else:
            submission.status = SubmissionStatus.FAILED

        db.commit()

    except Exception as e:
        submission.status = SubmissionStatus.ERROR
        submission.error_message = str(e)
        submission.completed_at = datetime.utcnow()
        db.commit()
    finally:
        db.close()


def get_submission(db: Session, submission_id: int) -> Optional[Submission]:
    """Get a submission by ID."""
    return db.query(Submission).filter(Submission.id == submission_id).first()
