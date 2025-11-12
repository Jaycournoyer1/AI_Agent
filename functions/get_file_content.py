import os
from google.genai import types
from functions.config import MAX_CHARS

def get_file_content(working_directory, file_path):
    try:
        # Get absolute path of the working directory 
        # Build absolute path to the target file
        abs_working = os.path.abspath(working_directory)  
        target = os.path.abspath(os.path.join(abs_working, file_path))  
        
        # Prevent access outside the working directory
        if not target.startswith(abs_working):  
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        # Ensure the target exists and is a regular file
        if not os.path.isfile(target):  
            return f'Error: File not found or is not a regular file: "{file_path}"'
        
        # Safely open the file for reading and read all file contents into a string
        with open(target, "r") as f:
            content = f.read()  
        
        # Truncate if longer than the max allowed characters
        if len(content) > MAX_CHARS:
            content = content[:MAX_CHARS] + f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
        
        # Return the (possibly truncated) file content
        return content

    # Catch and return unexpected errors as strings
    except Exception as e:
        return f"Error: {e}"
    
    
# Define a schema for reading a file's content
schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",  # Function name exposed to the model
    description=("Read the contents of a file within the working directory."),  # Describes the operation
    parameters=types.Schema(
        type=types.Type.OBJECT,  # Input structure type
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,  # File path is a string
                description=("Path to the file to read, relative to the working directory."),  # Explains what the path should reference
            ),
        },
        required=["file_path"],  # File path is required
    ),
)
