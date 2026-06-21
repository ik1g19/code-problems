"""Problem model."""
from sqlalchemy import Column, Integer, String, Text, Enum
import enum
from app.db.base import Base


class DifficultyLevel(str, enum.Enum):
    """Problem difficulty levels."""
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class Problem(Base):
    """Problem entity."""
    __tablename__ = "problems"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), unique=True, index=True, nullable=False)
    description = Column(Text, nullable=False)
    difficulty = Column(Enum(DifficultyLevel), default=DifficultyLevel.MEDIUM, nullable=False)
    category = Column(String(100), default="general", nullable=False)
