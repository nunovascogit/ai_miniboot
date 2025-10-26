import os
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Write or overwrite a file with the provided content.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Text content to write to the file.",
            ),
        },
        required=["file_path", "content"],
    ),
) 
def write_file(working_directory, file_path, content):
    abs_working = os.path.abspath(working_directory)
    abs_target = os.path.abspath(os.path.join(abs_working, file_path))

    if not abs_target.startswith(abs_working + os.sep):
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    parent = os.path.dirname(abs_target)
    if not os.path.isdir(parent):
        os.makedirs(parent, exist_ok=True)
    try:
        with open(abs_target, "w") as f:
            f.write(content)
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        return f"Error: {e}"
