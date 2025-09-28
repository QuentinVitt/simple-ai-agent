import os
from dotenv import load_dotenv
from google import genai
import sys
from google.genai import types
from functions.get_files_info import schema_get_files_info, schema_get_file_content, schema_run_python_file, schema_write_file, get_files_info, get_file_content, run_python_file, write_file

system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""

def call_function(function_call_part, verbose=False):
    fnc = {
        "get_files_info": get_files_info,
        "get_file_content": get_file_content,
        "run_python_file": run_python_file,
        "write_file": write_file
    }
    if verbose:
        print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    else:
        print(f" - Calling function: {function_call_part.name}")

    if function_call_part.name not in fnc:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_call_part.name,
                    response={"error": f"Unknown function: {function_call_part.name}"},
                )
            ],
        )
    selected_func = fnc[function_call_part.name]
    function_result = selected_func(working_directory="./calculator", **function_call_part.args)

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_call_part.name,
                response={"result": function_result},
            )
        ],
    )

    # function_call_result.parts[0].function_response.response

def main():
    print("Hello from simple-ai-agent!")

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    if len(sys.argv) < 2:
        print("error: no prompt detected")
        exit(1)

    user_prompt = sys.argv[1]

    verbose = True if len(sys.argv) >= 3 and sys.argv[2] == '--verbose' else False

    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_get_file_content,
            schema_run_python_file,
            schema_write_file,
        ]
    )

    if verbose:
        print(f"User prompt: {user_prompt}")

    for _ in range(20):

        try:
            response = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions], system_instruction=system_prompt,
                )
            )
        except Exception as e:
            print(f"Error - problems with getting response from agent: \n{e}")
            break

        if verbose:
            print("Prompt tokens:", response.usage_metadata.prompt_token_count)
            print("Response tokens:", response.usage_metadata.candidates_token_count)

        # Check if response.text exists and handle accordingly
        if not response.function_calls:
            print(response.text)
            break

        try:
            if response.candidates:
                for candidate in response.candidates:
                    messages.append(candidate.content)
        except Exception as e:
            continue

        try:
            function_responses = []
            for function_call_part in response.function_calls:
                function_call_result = call_function(function_call_part, verbose)

                if not function_call_result.parts or not function_call_result.parts[0].function_response:
                    raise Exception("fatal error: function response didn't exist")

                if verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")

                function_responses.append(function_call_result.parts[0])

            messages.append(
                types.Content(role="user", parts=function_responses),
            )

        except Exception as e:
            print(f'Error while executing function: {e}')
            break


if __name__ == "__main__":
    main()
