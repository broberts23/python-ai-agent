import os

from google.genai import types

from config import MAX_CHARS

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads up to MAX_CHARS from a file at the given path relative to the working directory, appending a truncation notice if the file is larger",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to read, relative to the working directory",
            ),
        },
        required=["file_path"],
    ),
)


def get_file_content(working_directory: str, file_path: str) -> str:
    """Return up to MAX_CHARS of the file at ``working_directory/file_path``.

    If the file is larger than MAX_CHARS a truncation notice is appended.
    Errors are returned as strings prefixed with "Error:".
    """
    try:
        working_directory = os.path.abspath(working_directory)
        target_file_path = os.path.normpath(os.path.join(working_directory, file_path))

        if (
            os.path.commonpath([working_directory, target_file_path])
            != working_directory
        ):
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        with open(target_file_path, "r", encoding="utf-8", errors="replace") as fh:
            content = fh.read(MAX_CHARS)
            extra = fh.read(1)
            if extra:
                content += (
                    f'\n[...File "{file_path}" truncated at {MAX_CHARS} characters]'
                )
            return content
    except Exception as e:
        return f"Error: {e}"
