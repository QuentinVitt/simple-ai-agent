from posix import listdir
import os
from . import config
import subprocess
from google.genai import types

def get_files_info(working_directory, directory="."):
    dir_path = os.path.join(working_directory, directory)

    if not os.path.abspath(dir_path).startswith(os.path.abspath(working_directory)):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

    if not os.path.isdir(dir_path):
        return f'Error: "{directory}" is not a directory'


    res = []
    for elem in os.listdir(dir_path):
        elem_path = os.path.join(dir_path, elem)
        res.append(f"- {elem}: file_size={os.path.getsize(elem_path)} bytes, is_dir={os.path.isdir(elem_path)}")

    return '\n'.join(res)

def get_file_content(working_directory, file_path):
    try:
        full_file_path = os.path.join(working_directory, file_path)

        if not os.path.abspath(full_file_path).startswith(os.path.abspath(working_directory)):
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(full_file_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        with open(full_file_path, 'r') as file:
            content = file.read()
            if len(content) > config.FILE_READ_CHARACTER_LIMIT:
                content = content[:config.FILE_READ_CHARACTER_LIMIT] + f'[...File "{file_path}" truncated at {config.FILE_READ_CHARACTER_LIMIT} characters]'

        return content

    except Exception as e:
        return "Error: " + str(e)

def write_file(working_directory, file_path, content):
    try:
        full_file_path = os.path.join(working_directory, file_path)

        if not os.path.abspath(full_file_path).startswith(os.path.abspath(working_directory)):
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

        with open(full_file_path, 'w') as file:
            file.write(content)

        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'

    except Exception as e:
        return "Error: " + str(e)

def run_python_file(working_directory, file_path, args=[]):

    full_file_path = os.path.join(working_directory, file_path)

    if not os.path.abspath(full_file_path).startswith(os.path.abspath(working_directory)):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    if not os.path.isfile(full_file_path):
        return f'Error: File "{file_path}" not found.'

    if not full_file_path.endswith('.py'):
        return f'Error: "{file_path}" is not a Python file.'

    try:
        arg_list = ["python3", file_path] + args

        result = subprocess.run(arg_list, timeout=30, capture_output=True, cwd=working_directory)

        if result.returncode != 0:
            return f'Process exited with code {result.returncode}'

        if not result.stdout and not result.stderr:
            return 'No output produced.'

        output = ""
        if result.stdout:
            output += "STDOUT:" + str(result.stdout)

        if result.stderr:
            output += "STDERR:" + str(result.stderr)

        return output

    except Exception as e:
        return f"Error: executing Python file: {e}"

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description=f"Get the content of the specified file, truncated at {config.FILE_READ_CHARACTER_LIMIT} characters.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file, relative to the working directory.",
            ),
        },
    ),
)

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run a python file, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Arguments given to the file, as a STRING",
                items=types.Schema(type=types.Type.STRING),
            ),
        },
    ),
)

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Overwrite the contents of a file, constrained to the working directory. If the file doesn't exist, it will be created.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file, relative to the working directory.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content that will be written in the file.",
            ),
        },
    ),
)
