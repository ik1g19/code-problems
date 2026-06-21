"""API integration tests."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.db.base import Base
from app.db.config import get_db
from app.db.init_db import init_db

# Use in-memory SQLite for tests
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture
def db():
    """Create fresh database for each test."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    init_db(db)
    yield db
    db.close()


@pytest.fixture
def client(db):
    """Create test client with test database."""
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_list_problems(client):
    """Test listing all problems."""
    response = client.get("/problems")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 3  # Should have seeded problems
    assert data[0]["title"]
    assert data[0]["difficulty"]


def test_get_problem_detail(client):
    """Test getting problem details with test cases."""
    response = client.get("/problems/1")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 1
    assert data["title"]
    assert data["description"]
    assert "test_cases" in data
    assert len(data["test_cases"]) >= 1


def test_get_nonexistent_problem(client):
    """Test getting non-existent problem."""
    response = client.get("/problems/9999")
    assert response.status_code == 404


def test_submit_code(client, db):
    """Test submitting code."""
    response = client.post(
        "/submissions",
        json={
            "problem_id": 1,
            "code": "print('hello')",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["problem_id"] == 1
    assert data["status"] == "pending"
    assert "id" in data


def test_submit_empty_code(client):
    """Test submitting empty code."""
    response = client.post(
        "/submissions",
        json={
            "problem_id": 1,
            "code": "   ",
        },
    )
    assert response.status_code == 400


def test_submit_to_nonexistent_problem(client):
    """Test submitting to non-existent problem."""
    response = client.post(
        "/submissions",
        json={
            "problem_id": 9999,
            "code": "print('test')",
        },
    )
    assert response.status_code == 400


def test_get_submission_status_pending(client):
    """Test getting submission status when pending."""
    # Create submission
    create_response = client.post(
        "/submissions",
        json={
            "problem_id": 1,
            "code": "print('test')",
        },
    )
    submission_id = create_response.json()["id"]

    # Get status
    response = client.get(f"/submissions/{submission_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == submission_id
    assert data["status"] == "pending"


def test_get_nonexistent_submission(client):
    """Test getting non-existent submission."""
    response = client.get("/submissions/9999")
    assert response.status_code == 404


def test_health_check(client):
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
