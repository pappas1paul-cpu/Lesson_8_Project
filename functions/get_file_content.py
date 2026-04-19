import os
from config import MAX_CHARS
from google.genai import types  # <--- MUST HAVE THIS

def get_file_content(working_directory, file_path):
    try:
        # 1. Path Resolution & Security
        working_dir_abs = os.path.abspath(working_directory)
        target_path = os.path.normpath(os.path.join(working_dir_abs, file_path))
        
        # Security Check: Ensure path is within the working directory
        valid_path = os.path.commonpath([working_dir_abs, target_path]) == working_dir_abs
        
        if not valid_path:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        
        # 2. Validation: Must be a file
        if not os.path.isfile(target_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'
        
        # 3. Read with Truncation
        with open(target_path, 'r', encoding='utf-8') as f:
            content = f.read(MAX_CHARS)
            
            # Check if there is more content after the limit
            if f.read(1):
                content += f'\n[...File "{file_path}" truncated at {MAX_CHARS} characters]'
            
            return content

    except Exception as e:
        # Catch any other OS errors (permissions, etc.)
        return f"Error: {str(e)}"


schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads the content of a specified file and returns it as a string. Large files are truncated.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file to read, relative to the working directory",
            ),
        },
        required=["file_path"]
    ),
)