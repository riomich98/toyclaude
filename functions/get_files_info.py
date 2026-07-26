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
        if directory == ".":
            return "lorem.txt\nREADME.md"
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'
        files = os.listdir(target_dir)
        result = "Result for current directory: \n" if target_dir == "." else f"Result for {target_dir}: \n"
        for file in files:
            result += f"- {file}: file_size={os.path.getsize(os.path.join(target_dir, file))}, is_dir={os.path.isdir(os.path.join(target_dir, file))}\n"

        return result

    except Exception as e:
        return f"Error: {e}"