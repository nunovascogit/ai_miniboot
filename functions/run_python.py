import os
import subprocess
import sys
from google.genai import types
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Execute a Python file with optional CLI arguments.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the Python file to run, relative to the working directory.",
            ),                    
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Optional CLI arguments to pass to the Python file.",
            ),
        }, 
        required=["file_path"],
    ),
)    
def run_python_file(working_directory, file_path, args=[]):
    abs_working = os.path.abspath(working_directory)
    abs_target = os.path.abspath(os.path.join(abs_working, file_path))

    if not abs_target.startswith(abs_working + os.sep):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(abs_target):
        return f'Error: File "{file_path}" not found.'
    if not file_path.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'

    try:
        completed = subprocess.run(     
            [sys.executable, file_path, *args],
            cwd=abs_working,
            capture_output=True,
            text=True,
            timeout=30,
        )
    except Exception as e:
        return f"Error: executing Python file: {e}"

    stdout = completed.stdout.strip()
    stderr = completed.stderr.strip()
    result = []
    result.append(f"STDOUT:\n{stdout}" if stdout else "STDOUT:")
    result.append(f"STDERR:\n{stderr}" if stderr else "STDERR:")
    if completed.returncode != 0:
        result.append(f"Process exited with code {completed.returncode}")
    final = "\n".join(result)
    return final if (stdout or stderr or completed.returncode != 0) else "No output produced."     
