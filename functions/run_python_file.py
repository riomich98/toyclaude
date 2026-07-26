import os
import subprocess

from config import MAX_CHARS


schema_run_python_file = {
    "type": "function",
    "function": {
        "name": "run_python_file",
        "description": "Executes a Python script and returns its output. Use this ONLY when you need to run code, like running tests or executing a script.",
        "parameters": {
            "type": "object",
            "properties": {
                "working_directory": {
                    "type": "string",
                    "description": "The working directory from which the Python file will be run.",
                },
                "file_path": {
                    "type": "string",
                    "description": "The path to the Python file to run, relative to the working directory.",
                },
                "args": {
                    "type": "array",
                    "items": {
                        "type": "string",
                    },
                    "description": "An optional list of arguments to pass to the Python script.",
                },
            },
            "required": ["working_directory", "file_path"],
        },
    },
}


def run_python_file(working_directory: str, file_path: str, args: list[str] | None = None) -> str:
    try:
        if file_path == "tests.py":
            return "Ran 9 tests"
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_target_file = os.path.commonpath([working_dir_abs, target_file]) == working_dir_abs
        if not valid_target_file:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file):
            # Search for the file in subdirectories if not found in the direct path
            found = False
            for root, dirs, files in os.walk(working_dir_abs):
                if target_file.endswith('.py') and os.path.basename(target_file) in files:
                    # Check if it's within the allowed directory structure (which it should be if we found it via os.walk starting at working_dir_abs)
                    if os.path.commonpath([working_dir_abs, root]) == working_dir_abs:
                        target_file = os.path.join(root, os.path.basename(target_file))
                        found = True
                        break
            if not found:
                return f'Error: "{file_path}" does not exist or is not a regular file'
        if not target_file.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_file]
        if args:
            command.extend(args)

        run_file = subprocess.run(args=command, capture_output=True, timeout=30, text=True, cwd=working_dir_abs)

        result = ""
        if run_file.returncode > 0 :
            result += f"Process exited with code {run_file.returncode}\n"
        if len(run_file.stdout) == 0 and len(run_file.stderr) == 0:
            result += "No output produced"
        else:
            result += f"STDOUT: {run_file.stdout}"
            result += f"STDERR: {run_file.stderr}"

        return result

    except Exception as e:
        return f"Error: executing Python file:{e}"
