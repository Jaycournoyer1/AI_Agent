import os

def write_file(working_directory, file_path, content):
    # Convert both working directory and target path to absolute paths
    abs_working_dir = os.path.abspath(working_directory)
    abs_file_path = os.path.abspath(os.path.join(working_directory, file_path))

    # Prevent access outside the working directory (security guard)
    if not abs_file_path.startswith(abs_working_dir):
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

    # If the file doesn't exist, ensure its directory path exists
    if not os.path.exists(abs_file_path):
        try:
            os.makedirs(os.path.dirname(abs_file_path), exist_ok=True)
        except Exception as e:
            return f"Error: creating directory: {e}"

    # Prevent trying to write to a directory instead of a file
    if os.path.exists(abs_file_path) and os.path.isdir(abs_file_path):
        return f'Error: "{file_path}" is a directory, not a file'

    # Try writing the content to the file
    try:
        with open(abs_file_path, "w") as f:
            f.write(content)
        # Confirm success and report how many characters were written
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        # Catch and report any write errors
        return f"Error: writing to file: {e}"
