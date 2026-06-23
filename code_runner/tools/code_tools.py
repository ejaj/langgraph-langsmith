"""
Code Runner Tools
=================
What: Tools for writing and running Python code
Why: Agent uses these to execute code tasks
When: Agent decides which tool to use based on task
"""

import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from langchain.tools import ToolRuntime, tool
from langgraph.graph import MessagesState


# ============================================================
# CUSTOM STATE
# ============================================================
class CodeRunnerState(MessagesState):
    """Extended state with code runner specific fields"""

    working_dir: str  # working directory for files
    executed_files: list  # list of files executed


# ============================================================
# CONTEXT
# ============================================================
@dataclass
class CodeRunnerContext:
    """Run-scoped context for code runner"""

    python_version: str = "3.11"
    max_timeout: int = 10


# ============================================================
# TOOL 1 - RUN PYTHON CODE
# ============================================================
@tool
def run_python(
    code: str, runtime: ToolRuntime[CodeRunnerContext, CodeRunnerState]
) -> str:
    """
    Execute Python code and return the output.

    Use this tool to run Python code and get the result.
    Always use print() to show output.

    Args:
        code: Python code to execute

    Returns:
        Output of the code or error message
    """
    try:
        # get timeout from context
        timeout = runtime.context.max_timeout

        # write code to temp file
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".py",
            delete=False,
        ) as f:
            f.write(code)
            temp_file = f.name

        # run the code
        result = subprocess.run(
            ["python", temp_file],
            capture_output=True,
            text=True,
            timeout=timeout,
        )

        # return output or error
        if result.returncode == 0:
            return result.stdout or "Code ran successfully with no output"
        else:
            return f"Error:\n{result.stderr}"

    except subprocess.TimeoutExpired:
        return f"Error: Code timed out after {timeout} seconds"
    except Exception as e:
        return f"Error: {str(e)}"
    finally:
        Path(temp_file).unlink(missing_ok=True)


# ============================================================
# TOOL 2 - WRITE CODE TO FILE
# ============================================================
@tool
def write_code(
    filename: str,
    code: str,
    runtime: ToolRuntime[CodeRunnerContext, CodeRunnerState],
) -> str:
    """
    Write Python code to a file.

    Use this tool to save code to a file for later use.

    Args:
        filename: Name of the file to write (e.g. solution.py)
        code: Python code to write

    Returns:
        Success or error message
    """
    try:
        # get working dir from state
        working_dir = runtime.state.get("working_dir", ".")
        path = Path(working_dir) / filename
        path.write_text(code)
        return f"Code written to {path} successfully!"
    except Exception as e:
        return f"Error writing file: {str(e)}"


# ============================================================
# TOOL 3 - READ FILE
# ============================================================
@tool
def read_file(
    filename: str,
    runtime: ToolRuntime[CodeRunnerContext, CodeRunnerState],
) -> str:
    """
    Read content of a file.

    Use this tool to read existing code or data from a file.

    Args:
        filename: Name of the file to read

    Returns:
        File content or error message
    """
    try:
        # get working dir from state
        working_dir = runtime.state.get("working_dir", ".")
        path = Path(working_dir) / filename

        if not path.exists():
            return f"Error: File {filename} not found"
        return path.read_text()
    except Exception as e:
        return f"Error reading file: {str(e)}"


# ============================================================
# ALL TOOLS
# ============================================================
TOOLS = [run_python, write_code, read_file]
