import os
import sys
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Read and return the contents of a file.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to read, relative to the working directory.",
            ),
        },
        required=["file_path"],
     ),       
)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

try:
    from config import MAX_CHARS
except Exception as e:

    MAX_CHARS = 10000

def get_file_content(working_directory, file_path="."):
    abs_working = os.path.abspath(working_directory)
    abs_target = os.path.abspath(os.path.join(abs_working, file_path))

    if not abs_target.startswith(abs_working + os.sep):
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

    if not os.path.isfile(abs_target):
        return f'Error: File not found or is not a regular file: "{file_path}"'

    try:
        with open(abs_target, "r") as f:
            data = f.read(MAX_CHARS + 1)
        if len(data) > MAX_CHARS:
            return data[:MAX_CHARS] + f'[...File "{file_path}" truncated at 10000 characters]'
        return data
    except Exception as e:
        return f"Error: {e}"
