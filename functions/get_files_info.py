import os

schema_get_files_info = {
    "type": "function",
    "function": {
        "name": "get_files_info",
        "description": "Lists files and their sizes within a directory. Use this ONLY when you need to see what files exist in a folder and their metadata.",
        "parameters": {
            "type": "object",
            "properties": {
                "working_directory": {
                    "type": "string",
                    "description": "The working directory from which to list files.",
                },
                "directory": {
                    "type": "string",
                    "description": "The directory to list files from, relative to the working directory.",
                },
            },
            "required": ["working_directory"],
        },
    },
}


def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        # --- REMOVED THE HARDCODED "IF DIRECTORY == '.'" BLOCK ---
        
        # 1. Convert working_dir to absolute path for safety
        working_dir_abs = os.path.abspath(working_directory)
        
        # 2. Join the working directory with the requested subdirectory
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
        
        # 3. Safety Check: Prevent "Directory Traversal" attacks 
        # (Ensures the user didn't pass "../../../etc/passwd")
        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        
        # 4. Check if the path actually exists and is a directory
        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'
        
        # 5. Get the REAL files from the filesystem
        files = os.listdir(target_dir)
        
        # Create the result string
        result = "Result for current directory: \n" if target_dir == os.path.abspath(working_dir_abs) else f"Result for {target_dir}: \n"
        
        for file in files:
            file_path = os.path.join(target_dir, file)
            file_size = os.path.getsize(file_path)
            is_dir = os.path.isdir(file_path)
            result += f"- {file}: file_size={file_size}, is_dir={is_dir}\n"
    
        return result
    
    except Exception as e:
        return f"Error: {e}"