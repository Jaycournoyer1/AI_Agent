import os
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