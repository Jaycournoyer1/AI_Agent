import os  # Provides file path operations
import subprocess  # Used to safely run external Python processes
from google.genai import types

def run_python_file(working_directory, file_path, args=None):
    # Safely handle default args to avoid mutable list reuse across calls
    if args is None:
        args = []

    # Resolve full paths to prevent directory traversal exploits
    abs_working_dir = os.path.abspath(working_directory)
    abs_file_path = os.path.abspath(os.path.join(working_directory, file_path))

    # Block attempts to run code outside the allowed working directory
    if not abs_file_path.startswith(abs_working_dir):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    # Validate that the target file exists and is a Python file
    if not os.path.exists(abs_file_path):
        return f'Error: File "{file_path}" not found.'
    if not file_path.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'

    try:
        # Construct the command list and run it in a restricted subprocess
        command = ["python", abs_file_path, *args]
        completed = subprocess.run(
            command,
            cwd=abs_working_dir,     # Execute inside the working directory
            capture_output=True,     # Capture both stdout and stderr safely
            text=True,               # Decode output from bytes to strings
            timeout=30               # Abort after 30s to prevent infinite loops
        )

        # Normalize and collect outputs
        stdout = completed.stdout.strip()
        stderr = completed.stderr.strip()
        parts = []

        if stdout:
            parts.append(f"STDOUT:\n{stdout}")   # Include normal output
        if stderr:
            parts.append(f"STDERR:\n{stderr}")   # Include error output
        if completed.returncode != 0:
            parts.append(f"Process exited with code {completed.returncode}")  # Non-zero exit

        # Return combined output or a fallback if no output was produced
        return "\n".join(parts) if parts else "No output produced."

    except Exception as e:
        # Catch unexpected runtime or OS-level errors gracefully
        return f"Error: executing Python file: {e}"



# Define a schema for executing Python files with optional arguments
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",  # Function name exposed to the model
    description=("Execute a Python file with optional CLI arguments."),  # Describes what this does
    parameters=types.Schema(
        type=types.Type.OBJECT,  # Parameters are structured as an object
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,  # Python file path
                description=("Path to the Python file to execute, relative to the working directory."),  # Clarifies what this field should be
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,  # Accepts an array for optional CLI arguments
                items=types.Schema(type=types.Type.STRING),  # Each argument must be a string
                description=("Optional command-line arguments to pass to the file."),  # Explains the field purpose
            ),
        },
        required=["file_path"],  # The file path is required, args are optional
    ),
)