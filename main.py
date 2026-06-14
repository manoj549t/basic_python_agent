import os
import argparse
import sys

from prompts import system_prompt
from call_functions import available_functions
from call_functions import call_function

from dotenv import load_dotenv
from google import genai
from google.genai import types

def main():
    print("Hello from llm-agent-1!")
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    if api_key is None: 
        raise RuntimeError("API Key not found")

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    messages: list[types.Content] = [
        types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
    ]

    client = genai.Client(api_key=api_key)

    for _ in range(20):
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(tools = [available_functions], system_instruction=system_prompt, temperature=0),
        )

        if response.usage_metadata is None: 
            raise RuntimeError("API Response failed")

        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

        for candidates in response.candidates:
            messages.append(candidates.content)

        if response.function_calls:
            for function_call in response.function_calls:
                result = call_function(function_call, args.verbose)

                if not result.parts:
                    raise RuntimeError(f"Empty parts in function call results when calling function: {function_call.name}({function_call.args})")

                if not result.parts[0].function_response:
                    raise RuntimeError(f"Empty function response in function call results when calling function: {function_call.name}({function_call.args})")

                if not result.parts[0].function_response.response:
                    raise RuntimeError(f"No response in function call results when calling function: {function_call.name}({function_call.args})")

                if args.verbose:
                    print(f"-> {result.parts[0].function_response.response}")     

                messages.append(types.Content(role="user", parts=result.parts))
       
        else:
            print(response.text)
            return

    print("Looped through maximum iterations available for the agent")
    sys.exit(1)

if __name__ == "__main__":
    main()
