"""Executor tests."""
import pytest
from unittest.mock import patch, MagicMock, Mock
from app.workers.executor import execute_user_code


@pytest.fixture
def mock_docker_client():
    """Mock Docker client for all tests."""
    with patch('app.workers.executor.get_docker_client') as mock_get_client:
        mock_client = MagicMock()
        mock_get_client.return_value = mock_client
        yield mock_client


def _mock_container_execution(mock_docker, passed: bool, output: str = ""):
    """Helper to mock a successful container execution."""
    mock_container = MagicMock()
    mock_container.logs.side_effect = lambda stdout=False, stderr=False: (
        output.encode() if stdout else b""
    )
    mock_docker.containers.run.return_value = mock_container


def test_simple_code_execution(mock_docker_client):
    """Test basic code execution."""
    # Mock container execution
    import json
    result_json = json.dumps({
        "passed": True,
        "output": "hello",
        "error": None,
        "execution_time_ms": 10,
    })
    
    mock_container = MagicMock()
    mock_container.logs.side_effect = lambda stdout=False, stderr=False: (
        result_json.encode() if stdout else b""
    )
    mock_docker_client.containers.run.return_value = mock_container
    
    code = "print('hello')"
    test_cases = [
        {
            "id": 1,
            "input_data": "",
            "expected_output": "hello",
        }
    ]

    result = execute_user_code(code, test_cases)
    assert result.passed
    assert len(result.test_results) == 1
    assert result.test_results[0]["passed"]


def test_code_with_input(mock_docker_client):
    """Test code that reads from stdin."""
    import json
    result_json = json.dumps({
        "passed": True,
        "output": "8",
        "error": None,
        "execution_time_ms": 15,
    })
    
    mock_container = MagicMock()
    mock_container.logs.side_effect = lambda stdout=False, stderr=False: (
        result_json.encode() if stdout else b""
    )
    mock_docker_client.containers.run.return_value = mock_container
    
    code = """
x = int(input())
y = int(input())
print(x + y)
"""
    test_cases = [
        {
            "id": 1,
            "input_data": "5\\n3",
            "expected_output": "8",
        }
    ]

    result = execute_user_code(code, test_cases)
    assert result.passed
    assert result.test_results[0]["passed"]


def test_incorrect_output(mock_docker_client):
    """Test when code produces incorrect output."""
    import json
    result_json = json.dumps({
        "passed": True,
        "output": "wrong",
        "error": None,
        "execution_time_ms": 5,
    })
    
    mock_container = MagicMock()
    mock_container.logs.side_effect = lambda stdout=False, stderr=False: (
        result_json.encode() if stdout else b""
    )
    mock_docker_client.containers.run.return_value = mock_container
    
    code = "print('wrong')"
    test_cases = [
        {
            "id": 1,
            "input_data": "",
            "expected_output": "correct",
        }
    ]

    result = execute_user_code(code, test_cases)
    assert not result.passed
    assert not result.test_results[0]["passed"]


def test_container_error(mock_docker_client):
    """Test when container reports error."""
    import json
    result_json = json.dumps({
        "passed": False,
        "output": None,
        "error": "ZeroDivisionError: division by zero",
        "execution_time_ms": 5,
    })
    
    mock_container = MagicMock()
    mock_container.logs.side_effect = lambda stdout=False, stderr=False: (
        result_json.encode() if stdout else b""
    )
    mock_docker_client.containers.run.return_value = mock_container
    
    code = "print(1/0)"
    test_cases = [
        {
            "id": 1,
            "input_data": "",
            "expected_output": "0",
        }
    ]

    result = execute_user_code(code, test_cases)
    assert not result.passed
    assert "error" in result.test_results[0]


def test_multiple_test_cases(mock_docker_client):
    """Test with multiple test cases."""
    import json
    
    # Mock different outputs for each call
    results = [
        json.dumps({"passed": True, "output": "10", "error": None, "execution_time_ms": 5}),
        json.dumps({"passed": True, "output": "20", "error": None, "execution_time_ms": 5}),
        json.dumps({"passed": True, "output": "0", "error": None, "execution_time_ms": 5}),
    ]
    
    mock_container = MagicMock()
    call_count = [0]
    
    def mock_logs(stdout=False, stderr=False):
        if stdout:
            result = results[call_count[0]]
            call_count[0] += 1
            return result.encode()
        return b""
    
    mock_container.logs.side_effect = mock_logs
    mock_docker_client.containers.run.return_value = mock_container
    
    code = """
n = int(input())
print(n * 2)
"""
    test_cases = [
        {"id": 1, "input_data": "5", "expected_output": "10"},
        {"id": 2, "input_data": "10", "expected_output": "20"},
        {"id": 3, "input_data": "0", "expected_output": "0"},
    ]

    result = execute_user_code(code, test_cases)
    assert result.passed
    assert len(result.test_results) == 3
    assert all(r["passed"] for r in result.test_results)


def test_partial_failures(mock_docker_client):
    """Test with some passing and some failing test cases."""
    import json
    
    results = [
        json.dumps({"passed": True, "output": "5", "error": None, "execution_time_ms": 5}),
        json.dumps({"passed": True, "output": "10", "error": None, "execution_time_ms": 5}),
        json.dumps({"passed": True, "output": "0", "error": None, "execution_time_ms": 5}),
    ]
    
    mock_container = MagicMock()
    call_count = [0]
    
    def mock_logs(stdout=False, stderr=False):
        if stdout:
            result = results[call_count[0]]
            call_count[0] += 1
            return result.encode()
        return b""
    
    mock_container.logs.side_effect = mock_logs
    mock_docker_client.containers.run.return_value = mock_container
    
    code = """
n = int(input())
print(n)
"""
    test_cases = [
        {"id": 1, "input_data": "5", "expected_output": "5"},  # Pass
        {"id": 2, "input_data": "10", "expected_output": "20"},  # Fail
        {"id": 3, "input_data": "0", "expected_output": "0"},  # Pass
    ]

    result = execute_user_code(code, test_cases)
    assert not result.passed
    assert result.test_results[0]["passed"]
    assert not result.test_results[1]["passed"]
    assert result.test_results[2]["passed"]


def test_execution_time_measured(mock_docker_client):
    """Test that execution time is measured."""
    import json
    result_json = json.dumps({
        "passed": True,
        "output": "test",
        "error": None,
        "execution_time_ms": 8,
    })
    
    mock_container = MagicMock()
    mock_container.logs.side_effect = lambda stdout=False, stderr=False: (
        result_json.encode() if stdout else b""
    )
    mock_docker_client.containers.run.return_value = mock_container
    
    code = "print('test')"
    test_cases = [{"id": 1, "input_data": "", "expected_output": "test"}]

    result = execute_user_code(code, test_cases)
    assert result.execution_time_ms > 0


def test_docker_container_called_correctly(mock_docker_client):
    """Test that Docker container is called with correct parameters."""
    import json
    result_json = json.dumps({
        "passed": True,
        "output": "output",
        "error": None,
        "execution_time_ms": 5,
    })
    
    mock_container = MagicMock()
    mock_container.logs.side_effect = lambda stdout=False, stderr=False: (
        result_json.encode() if stdout else b""
    )
    mock_docker_client.containers.run.return_value = mock_container
    
    code = "print('output')"
    test_cases = [{"id": 1, "input_data": "input", "expected_output": "output"}]

    result = execute_user_code(code, test_cases)
    
    # Verify Docker container.run was called with security parameters
    mock_docker_client.containers.run.assert_called()
    call_kwargs = mock_docker_client.containers.run.call_args[1]
    
    # Check security parameters
    assert call_kwargs["mem_limit"] == "256m"
    assert call_kwargs["cap_drop"] == ["ALL"]
    assert call_kwargs["security_opt"] == ["no-new-privileges:true"]
    assert call_kwargs["read_only"] is True
