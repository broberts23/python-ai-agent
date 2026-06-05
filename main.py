import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types


def main():
    load_dotenv()

    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    model = "gemini-2.5-flash"
    parser = argparse.ArgumentParser(description="Chatbot.")
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    args = parser.parse_args()
    # content = args.user_prompt

    messages: list[types.Content] = [
        types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
    ]

    response = client.models.generate_content(
        model=model, contents=messages
    )

    # print("User prompt: {}".format(content))
    # response = client.models.generate_content(model=model, contents=content)

    if response.usage_metadata is not None:
        if args.verbose:
            print("User prompt: {}".format(args.user_prompt))
            print("Prompt tokens: {}".format(
                response.usage_metadata.prompt_token_count))
            print("Response tokens: {}".format(
                response.usage_metadata.candidates_token_count))
    else:
        raise RuntimeError("Response does not contain usage metadata.")
    print("Response: \n{}".format(response.text))


if __name__ == "__main__":
    main()
