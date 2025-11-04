import os
import sys
from dotenv import load_dotenv
from google import genai


def main():
    load_dotenv()  # Load environment variables from .env file
    api_key = os.environ.get("GEMINI_API_KEY")

    # Handles missing or unset GEMINI_API_KEY so the program fails clearly
    if not api_key:
        print("Missing GEMINI_API_KEY in .env", file=sys.stderr)
        sys.exit(1)  # Exit with a non-zero code so tests detect failure

    client = genai.Client(api_key=api_key)

    # Generates model output for the required Boot.dev prompt
    response = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents="Why is Boot.dev such a great place to learn backend development? Use one paragraph maximum."
    )

    # Ensures output order/format matches assignment expectations
    print(response.text)
    print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
    print(f"Response tokens: {response.usage_metadata.candidates_token_count}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        # Catches unexpected runtime errors (e.g., network, quota) and reports cleanly
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)  # Exit non-zero so automated tests or scripts detect failure


