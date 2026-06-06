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

        if function_name == "get_file_content":
            file_path = args.get("file_path")
            if not file_path:
                return 'Error: "file_path" is required for get_file_content'
            return get_file_content(
                working_directory=working_directory, file_path=file_path
            )

        if function_name == "write_file":
            file_path = args.get("file_path")
            content = args.get("content", "")
            if file_path is None:
                return 'Error: "file_path" is required for write_file'
            return write_file(
                working_directory=working_directory,
                file_path=file_path,
                content=content,
            )

        if function_name == "run_python_file":
            file_path = args.get("file_path")
            run_args = args.get("args")
            if not file_path:
                return 'Error: "file_path" is required for run_python_file'
            return run_python_file(
                working_directory=working_directory,
                file_path=file_path,
                args=run_args,
            )

        return f'Error: Unknown function "{function_name}"'
    except Exception as e:
        return f"Error: {e}"
