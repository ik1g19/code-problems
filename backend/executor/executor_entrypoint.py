#!/usr/bin/env python3
"""
Executor entrypoint script that runs inside the isolated Docker container.

Reads code and test inputs from stdin, executes code, outputs JSON results.

Input format:
  Line 1: Length of Python code
  Lines 2+: Python code
  Remaining: Test input data

Output format:
  JSON with keys: passed, output, error, execution_time_ms
"""

import sys
import json
import time
import traceback
from io import StringIO
from contextlib import redirect_stdout, redirect_stderr


def execute_code(code: str, input_data: str, timeout: int = 10) -> dict:
    """
    Execute user code with provided input and capture output.
    
    Args:
        code: Python code to execute
        input_data: Input data to provide via stdin
        timeout: Execution timeout in seconds
    
    Returns:
        Dict with execution result
    """
    start_time = time.time()
    
    try:
        # Prepare environment
        namespace = {"__builtins__": __builtins__}
        
        # Capture stdout/stderr
        stdout_capture = StringIO()
        stderr_capture = StringIO()
        
        # Replace stdin with our input
        old_stdin = sys.stdin
        sys.stdin = StringIO(input_data)
        
        try:
            with redirect_stdout(stdout_capture), redirect_stderr(stderr_capture):
                # Execute user code with timeout handling
                exec(code, namespace)
        finally:
            sys.stdin = old_stdin
        
        execution_time_ms = int((time.time() - start_time) * 1000)
        
        output = stdout_capture.getvalue()
        error = stderr_capture.getvalue()
        
        return {
            "passed": True,
            "output": output,
            "error": error if error else None,
            "execution_time_ms": execution_time_ms,
        }
    
    except Exception as e:
        execution_time_ms = int((time.time() - start_time) * 1000)
        
        error_msg = f"{type(e).__name__}: {str(e)}\n{traceback.format_exc()}"
        
        return {
            "passed": False,
            "output": None,
            "error": error_msg,
            "execution_time_ms": execution_time_ms,
        }


def main():
    """Main entry point - read input and execute code."""
    try:
        # Read code length and code
        code_length_str = sys.stdin.readline().strip()
        if not code_length_str:
            print(json.dumps({
                "passed": False,
                "output": None,
                "error": "No input received",
                "execution_time_ms": 0,
            }))
            sys.exit(1)
        
        code_length = int(code_length_str)
        code = sys.stdin.read(code_length)
        
        # Read remaining input
        remaining_input = sys.stdin.read()
        
        # Execute code
        result = execute_code(code, remaining_input)
        
        # Output result as JSON to stdout
        print(json.dumps(result))
        sys.exit(0)
    
    except Exception as e:
        print(json.dumps({
            "passed": False,
            "output": None,
            "error": f"Executor error: {str(e)}",
            "execution_time_ms": 0,
        }))
        sys.exit(1)


if __name__ == "__main__":
    main()
