from google.genai import types

from functions.get_files_info import schema_get_files_info

# Create a Tool object that lists all functions the model is allowed to call
# For now, we only include get_files_info — more will be added later
available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
    ]
)