import os
from dotenv import load_dotenv
from google import genai
import sys
from google.genai import types

def main():
    print("Hello from simple-ai-agent!")

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    if len(sys.argv) < 2:
        print("error: no prompt detected")
        exit(1)

    user_prompt = sys.argv[1]

    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    response = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents=messages,
    )

    verbose = True if len(sys.argv) >= 3 and sys.argv[2] == '--verbose' else False


    if verbose:
        print(f"User prompt: {user_prompt}")

    print(response.text)

    if verbose:
        print("Prompt tokens:", response.usage_metadata.prompt_token_count)
        print("Response tokens:", response.usage_metadata.candidates_token_count)


if __name__ == "__main__":
    main()
