"""Submission schemas."""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class SubmissionCreate(BaseModel):
    """Schema for creating a submission."""
    problem_id: int
    code: str


class TestResultSchema(BaseModel):
    """Result of a single test case execution."""
    test_case_id: int
    passed: bool
    expected_output: str
    actual_output: Optional[str] = None
    error: Optional[str] = None


class SubmissionResponse(BaseModel):
    """Schema for submission response (used for polls)."""
    id: int
    problem_id: int
    status: str
    execution_time_ms: Optional[int] = None
    created_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class SubmissionDetailResponse(BaseModel):
    """Detailed submission response with results."""
    id: int
    problem_id: int
    status: str
    execution_time_ms: Optional[int] = None
    error_message: Optional[str] = None
    results: Optional[List[TestResultSchema]] = None
    passed_count: Optional[int] = None
    total_count: Optional[int] = None
    created_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True
