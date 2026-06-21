"""Problem schemas."""
from pydantic import BaseModel
from typing import List, Optional
from app.models.problem import DifficultyLevel


class ProblemCreate(BaseModel):
    """Schema for creating a problem."""
    title: str
    description: str
    difficulty: DifficultyLevel = DifficultyLevel.MEDIUM
    category: str = "general"


class ProblemResponse(BaseModel):
    """Schema for problem list response."""
    id: int
    title: str
    difficulty: str
    category: str

    class Config:
        from_attributes = True


class TestCaseSchema(BaseModel):
    """Nested test case in problem detail."""
    id: int
    input_data: str
    expected_output: str

    class Config:
        from_attributes = True


class ProblemDetailResponse(BaseModel):
    """Schema for detailed problem response with visible test cases."""
    id: int
    title: str
    description: str
    difficulty: str
    category: str
    test_cases: List[TestCaseSchema]

    class Config:
        from_attributes = True
