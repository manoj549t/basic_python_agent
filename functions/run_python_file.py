import os
import subprocess
import pdb

def run_python_file(working_directory: str, file_path: str, args: list[str] | None = None) -> str:
    try:
        abs_path = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(abs_path, file_path))
        valid = os.path.commonpath([abs_path, target_file]) == abs_path
    except Exceptions as e:
        return f'Error: executing Python file: {e}'

    if not valid:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    if not os.path.isfile(target_file):
        return f'Error: "{file_path}" does not exist or is not a regular file'

    if file_path[-3:] != ".py":
        return f'Error: "{file_path}" is not a Python file'


    command = ["python", target_file]
    
    if args:
        command.extend(args)

    output = ""
    try:
        result   = subprocess.run(command, cwd=abs_path, capture_output=True, text=True,  timeout=5)
        
        if result.stderr == "" and result.stdout == "":
            output = "No output produced"
        else:
            if result.stdout and result.stdout.strip():
                output += "STDOUT: " + result.stdout + "\n"
            
            if result.stderr and result.stderr.strip():
                output += "STDERR: " + result.stderr    

    except subprocess.TimeoutExpired as e:
        output =  f"Error: executing Python file: {e}"
    except subprocess.CalledProcessError as e:
        output = f"Process exited with code {e.returncode}"

    return output    

