"""Database utilities."""
from app.db.config import engine
from app.db.base import Base


def create_tables():
    """Create all tables in the database."""
    Base.metadata.create_all(bind=engine)
