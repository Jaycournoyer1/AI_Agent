import os
import sys
from google import genai
from google.genai import types
from dotenv import load_dotenv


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

def generate_content(client, messages, verbose):
    response = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents=messages,
    )

    # Ensures output order/format matches assignment expectations
    if verbose:
        print("Prompt tokens:", response.usage_metadata.prompt_token_count)
        print("Response tokens:", response.usage_metadata.candidates_token_count)
    print("Response:")
    print(response.text)
    
if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        # Catches unexpected runtime errors (e.g., network, quota) and reports cleanly
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)  # Exit non-zero so automated tests or scripts detect failure


