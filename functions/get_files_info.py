import os
from google.genai import types

def get_files_info(working_directory, directory="."):
    """
    Return a string describing the contents of `directory` (relative to `working_directory`).
    Always return a string. On any problem, return a string beginning with 'Error:'.
    """
    try:
        # 1) Resolve paths safely
        abs_working = os.path.abspath(working_directory)
        target = os.path.abspath(os.path.join(abs_working, directory))

        # 2) Guardrail: ensure target stays inside working_directory
        abs_working_with_sep = abs_working if abs_working.endswith(os.sep) else abs_working + os.sep
        if not (target == abs_working or target.startswith(abs_working_with_sep)):
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        # 3) Validate it's a directory
        if not os.path.isdir(target):
            return f'Error: "{directory}" is not a directory'

        # 4) Build listing lines
        entries = []
        for name in os.listdir(target):
            entry_path = os.path.join(target, name)
            is_dir = os.path.isdir(entry_path)
            try:
                size = os.path.getsize(entry_path)
            except OSError as e:
                return f"Error: Could not read size for '{name}': {e}"
            entries.append(f"- {name}: file_size={size} bytes, is_dir={str(is_dir)}")

        # 5) Join into a single string
        return "\n".join(entries)

    except Exception as e:
        return f"Error: {e}"
    
    
# expose a schema that the LLM can “see”
schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description=("Lists files in the specified directory along with their sizes, constrained to the working directory"),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description=(
                    "Directory to list, relative to the working directory. "
                    "Use '.' for the working directory."
                ),
            ),
        },
    ),
)