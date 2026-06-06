from typing import Any

from google.genai import types

from functions.get_file_content import get_file_content, schema_get_file_content
from functions.get_files_info import get_files_info, schema_get_files_info
from functions.run_python_file import run_python_file, schema_run_python_file
from functions.write_file import schema_write_file, write_file

available_functions = types.Tool(
    function_declarations=[
        schema_get_file_content,
        schema_get_files_info,
        schema_run_python_file,
        schema_write_file,
    ],
)


def call_function(
    function_name: str,
    function_args: dict[str, Any] | None,
    working_directory: str = ".",
) -> str:
    """Execute a supported function call and return its text result."""
    args = function_args or {}

    try:
        if function_name == "get_files_info":
            directory = args.get("directory", ".")
            return get_files_info(
                working_directory=working_directory, directory=directory
            )

        return f'Error: Unknown function "{function_name}"'
    except Exception as e:
        return f"Error: {e}"
