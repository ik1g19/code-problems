"""Database initialization with seed data."""
from sqlalchemy.orm import Session
from app.models import Problem, TestCase
from app.models.problem import DifficultyLevel


def init_db(db: Session) -> None:
    """Initialize database with seed data."""
    # Check if problems already exist
    if db.query(Problem).first() is not None:
        return

    # Create sample problems
    problem1 = Problem(
        title="Two Sum",
        description="Given an array of integers nums and an integer target, return the indices of the two numbers that add up to target.\n\nYou may assume that each input has exactly one solution, and you may not use the same element twice.",
        difficulty=DifficultyLevel.EASY,
        category="array",
    )
    problem2 = Problem(
        title="Valid Parentheses",
        description="Given a string s containing just the characters '(', ')', '{', '}', '[' and ']', determine if the input string is valid.\n\nAn input string is valid if:\n1. Open brackets must be closed by the same type of brackets.\n2. Open brackets must be closed in the correct order.",
        difficulty=DifficultyLevel.EASY,
        category="stack",
    )
    problem3 = Problem(
        title="Reverse String",
        description="Write a function that reverses a string. The input string is given as an array of characters s.\n\nYou must do this by modifying the input array in-place with O(1) extra memory.",
        difficulty=DifficultyLevel.EASY,
        category="string",
    )

    db.add_all([problem1, problem2, problem3])
    db.commit()

    # Refresh to get IDs
    db.refresh(problem1)
    db.refresh(problem2)
    db.refresh(problem3)

    # Create test cases for Two Sum
    test_cases_p1 = [
        TestCase(
            problem_id=problem1.id,
            input_data="[2,7,11,15]\n9",
            expected_output="0 1",
            visible=True,
        ),
        TestCase(
            problem_id=problem1.id,
            input_data="[3,2,4]\n6",
            expected_output="1 2",
            visible=True,
        ),
        TestCase(
            problem_id=problem1.id,
            input_data="[3,3]\n6",
            expected_output="0 1",
            visible=False,
        ),
    ]

    # Create test cases for Valid Parentheses
    test_cases_p2 = [
        TestCase(
            problem_id=problem2.id,
            input_data="()",
            expected_output="True",
            visible=True,
        ),
        TestCase(
            problem_id=problem2.id,
            input_data="()[]{}" ,
            expected_output="True",
            visible=True,
        ),
        TestCase(
            problem_id=problem2.id,
            input_data="(]",
            expected_output="False",
            visible=True,
        ),
        TestCase(
            problem_id=problem2.id,
            input_data="([)]",
            expected_output="False",
            visible=False,
        ),
    ]

    # Create test cases for Reverse String
    test_cases_p3 = [
        TestCase(
            problem_id=problem3.id,
            input_data="hello",
            expected_output="olleh",
            visible=True,
        ),
        TestCase(
            problem_id=problem3.id,
            input_data="a",
            expected_output="a",
            visible=True,
        ),
        TestCase(
            problem_id=problem3.id,
            input_data="ab",
            expected_output="ba",
            visible=False,
        ),
    ]

    db.add_all(test_cases_p1 + test_cases_p2 + test_cases_p3)
    db.commit()
