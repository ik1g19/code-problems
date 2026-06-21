"""TestCase model."""
from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base import Base


class TestCase(Base):
    """Test case entity."""
    __tablename__ = "test_cases"

    id = Column(Integer, primary_key=True, index=True)
    problem_id = Column(Integer, ForeignKey("problems.id"), nullable=False, index=True)
    input_data = Column(Text, nullable=False)  # Can be JSON or raw string
    expected_output = Column(Text, nullable=False)
    visible = Column(Boolean, default=False, nullable=False)  # Show to user in problem details
    
    problem = relationship("Problem")
