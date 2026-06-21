"""Code executor for running user submissions in Docker containers."""
import json
import time
import logging
from typing import List, Dict, Any, Optional
import docker
from docker.errors import DockerException, ImageNotFound, APIError


logger = logging.getLogger(__name__)

# Docker client (lazy initialized)
_docker_client = None


def get_docker_client():
    """Get or create Docker client."""
    global _docker_client
    if _docker_client is None:
        _docker_client = docker.from_env()
    return _docker_client


class ExecutionResult:
    """Result of code execution."""
    def __init__(
        self,
        test_results: List[Dict[str, Any]],
        execution_time_ms: int,
        error: Optional[str] = None,
    ):
        self.test_results = test_results
        self.execution_time_ms = execution_time_ms
        self.error = error
        self.passed = all(r.get("passed", False) for r in test_results) if test_results else False


def _prepare_container_input(code: str, input_data: str) -> str:
    """
    Prepare input for executor container.
    
    Format:
      Line 1: Length of code (to handle multiline code safely)
      Lines 2+: Code
      Remaining: Input data
    """
    code_length = len(code)
    return f"{code_length}\n{code}{input_data}"


def _execute_in_container(
    code: str,
    input_data: str,
    timeout: int = 10,
) -> Dict[str, Any]:
    """
    Execute code in an isolated Docker container.
    
    Args:
        code: Python code to execute
        input_data: Input data for stdin
        timeout: Timeout in seconds
    
    Returns:
        Dict with execution result
    """
    try:
        client = get_docker_client()
        
        # Prepare input
        container_input = _prepare_container_input(code, input_data)
        
        # Run container with isolation
        container = client.containers.run(
            "code-problems-executor:latest",
            command=["python", "-c", container_input],
            stdout=True,
            stderr=True,
            remove=False,  # Don't auto-remove so we can inspect errors
            mem_limit="256m",  # Memory limit
            memswap_limit="256m",  # No swap
            cap_drop=["ALL"],  # Drop all capabilities
            security_opt=["no-new-privileges:true"],  # Disable privilege escalation
            read_only=True,  # Read-only root filesystem (except /tmp)
            tmpfs={"/tmp": "size=64m,mode=1777"},  # Small writable /tmp
        )
        
        # Get output
        output = container.logs(stdout=True, stderr=False).decode()
        error = container.logs(stdout=False, stderr=True).decode()
        
        # Clean up container
        container.remove(force=True)
        
        # Parse result
        try:
            result = json.loads(output)
            return result
        except json.JSONDecodeError:
            return {
                "passed": False,
                "output": output,
                "error": f"Failed to parse container output: {error}",
                "execution_time_ms": 0,
            }
    
    except Exception as e:
        logger.error(f"Container execution error: {str(e)}", exc_info=True)
        return {
            "passed": False,
            "output": None,
            "error": f"Execution error: {str(e)}",
            "execution_time_ms": 0,
        }


def execute_user_code(
    code: str,
    test_cases: List[Dict[str, str]],
    timeout: int = 10,
) -> ExecutionResult:
    """
    Execute user code against test cases in Docker containers.

    Args:
        code: Python code as string
        test_cases: List of dicts with 'id', 'input_data', 'expected_output'
        timeout: Timeout in seconds per test case

    Returns:
        ExecutionResult with test results and execution time
    """
    start_time = time.time()
    test_results = []

    for test_case in test_cases:
        test_id = test_case["id"]
        input_data = test_case["input_data"]
        expected_output = test_case["expected_output"].strip()

        try:
            # Execute in container
            container_result = _execute_in_container(code, input_data, timeout)
            
            # Check if execution was successful
            if not container_result.get("passed"):
                test_results.append({
                    "test_case_id": test_id,
                    "passed": False,
                    "expected_output": expected_output,
                    "actual_output": container_result.get("output"),
                    "error": container_result.get("error"),
                })
            else:
                # Compare output
                actual_output = (container_result.get("output") or "").strip()
                passed = actual_output == expected_output
                
                test_results.append({
                    "test_case_id": test_id,
                    "passed": passed,
                    "expected_output": expected_output,
                    "actual_output": actual_output,
                    "error": None if passed else "Output mismatch",
                })

        except Exception as e:
            logger.error(f"Test execution error for case {test_id}: {str(e)}", exc_info=True)
            test_results.append({
                "test_case_id": test_id,
                "passed": False,
                "expected_output": expected_output,
                "actual_output": None,
                "error": str(e),
            })

    execution_time_ms = (time.time() - start_time)
    return ExecutionResult(test_results, execution_time_ms)
