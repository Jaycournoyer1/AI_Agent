from google.genai import types

from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.run_python_file import schema_run_python_file
from functions.write_file_content import schema_write_file

# Bundle all available function schemas into a single Tool object
available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,  # List files or directories
        schema_get_file_content,  # Read file content
        schema_run_python_file,  # Run a Python script
        schema_write_file,  # Write or overwrite a file
    ]
)