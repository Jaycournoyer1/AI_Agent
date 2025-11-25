import os
import sys
from google import genai
from google.genai import types
from dotenv import load_dotenv

from prompts import system_prompt
from functions.get_files_info import schema_get_files_info
from call_function import available_functions, call_function


def main():
    load_dotenv()  # Load environment variables from .env file
    api_key = os.environ.get("GEMINI_API_KEY")

    # Handles missing or unset GEMINI_API_KEY so the program fails clearly
    if not api_key:
        print("Missing GEMINI_API_KEY in .env", file=sys.stderr)
        sys.exit(1)  # Exit with a non-zero code so tests detect failure
    
    # Parse CLI args and require a prompt
    args = sys.argv[1:]

    # Detect optional --verbose flag and remove it from args
    verbose = "--verbose" in sys.argv
    args = []
    for arg in sys.argv[1:]:
        if not arg.startswith("--"):
            args.append(arg)

    if not args:
        print("AI Code Assistant")
        print('\nUsage: python main.py "your prompt here" [--verbose]')
        print('Example: python main.py "How do I build a calculator app?"')
        sys.exit(1)
    
    # Build the actual user prompt from remaining args
    user_prompt = " ".join(args)
    
    # Show the prompt only when verbose
    if verbose:
        print(f"User prompt: {user_prompt}")
    
    client = genai.Client(api_key=api_key)
    
    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    # Generates model output for the required Boot.dev prompt
    generate_content(client, messages, verbose)

# Generates a response from the Gemini model using the system prompt to override user input
def generate_content(client, messages, verbose):
    for i in range(20):
        try:
            response = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions], system_instruction=system_prompt
                ),
            )
            # Ensures output order/format matches assignment expectations
            if verbose:
                print("Prompt tokens:", response.usage_metadata.prompt_token_count)
                print("Response tokens:", response.usage_metadata.candidates_token_count)
                
            for candidate in response.candidates:
                messages.append(candidate.content)
                
            no_function_call = not response.function_calls
            has_text_response = bool(response.text and response.text.strip())
            if no_function_call and has_text_response:
                print("Final response:")
                print(response.text)
                break

            function_responses = []
            for function_call_part in response.function_calls:
                function_call_result = call_function(function_call_part, verbose)
                if (
                    not function_call_result.parts
                    or not function_call_result.parts[0].function_response
                ):
                    raise Exception("empty function call result")
                if verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
                function_responses.append(function_call_result.parts[0])
            
            if not function_responses:
                raise Exception("no function responses generated, exiting.")
            
            # Wrap all tool responses into a single "user" message
            tool_message = types.Content(
                role="user",
                parts=function_responses,
            )
            messages.append(tool_message)
            
        except Exception as e:
            print(f"Error: {e}")
            break
    
    

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        # Catches unexpected runtime errors (e.g., network, quota) and reports cleanly
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)  # Exit non-zero so automated tests or scripts detect failure



