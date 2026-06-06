import os
import subprocess

from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file at the given path relative to the working directory, optionally passing command-line arguments, and returns its stdout (or stderr on failure)",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the Python file to execute, relative to the working directory (must end in .py)",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                    description="A single command-line argument to pass to the script",
                ),
                description="Optional list of string arguments to forward to the Python script",
            ),
        },
        required=["file_path"],
    ),
)


def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    """Run a Python file and return its output.

    Args:
        working_directory: The base directory to resolve the file path against.
        file_path: The relative path to the Python file to run.
        args: Optional list of string arguments to pass to the script.
    Returns:
        The standard output from running the Python file, or an error message if it fails.
    """
    try:
        working_directory = os.path.abspath(working_directory)
        target_file_path = os.path.normpath(os.path.join(working_directory, file_path))

        if (
            os.path.commonpath([working_directory, target_file_path])
            != working_directory
        ):
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not target_file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        result = subprocess.run(
            ["python", target_file_path] + (args or []),
            capture_output=True,
            text=True,
            cwd=working_directory,
            timeout=30,
        )
        if result.returncode != 0:
            return (
                f"Error: Script exited with code {result.returncode}\n{result.stderr}"
            )
        if not result.stdout and not result.stderr:
            return "No output produced"
        if result.stderr:
            return f"STDERR:\n{result.stderr}"
        return f"STDOUT:\n{result.stdout}"

    except Exception as e:
        return f"Error: executing Python file: {e}"
