"""Test case schemas."""
from pydantic import BaseModel


class TestCaseResponse(BaseModel):
    """Schema for test case response."""
    id: int
    input_data: str
    expected_output: str
    visible: bool

    class Config:
        from_attributes = True
