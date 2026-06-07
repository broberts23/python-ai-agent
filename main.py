import argparse
import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

from functions.call_function import available_functions, call_function
from prompts import system_prompt


def main():
    load_dotenv()

    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    model = "gemini-2.5-flash"
    parser = argparse.ArgumentParser(description="Chatbot.")
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    args = parser.parse_args()

    messages: list[types.Content] = [
        types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
    ]

    max_iterations = 20
    for _ in range(max_iterations):
        response = client.models.generate_content(
            model=model,
            contents=messages,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                # temperature=0,
                tools=[available_functions],
            ),
        )

        if response.usage_metadata is not None:
            if args.verbose:
                print("User prompt: {}".format(args.user_prompt))
                print(
                    "Prompt tokens: {}".format(
                        response.usage_metadata.prompt_token_count)
                )
                print(
                    "Response tokens: {}".format(
                        response.usage_metadata.candidates_token_count
                    )
                )
        else:
            raise RuntimeError("Response does not contain usage metadata.")

        # Append every candidate's content to the conversation history so the
        # model can see its own prior turns (text and/or tool calls) in
        # subsequent iterations.
        if response.candidates:
            for candidate in response.candidates:
                if candidate.content is not None:
                    messages.append(candidate.content)

        if response.function_calls:
            # Add the model's tool-call turn before sending tool results back.
            if response.candidates and response.candidates[0].content is not None:
                messages.append(response.candidates[0].content)

            function_results: list[types.Part] = []
            for function_call in response.function_calls:
                function_call_result = call_function(
                    function_call, verbose=args.verbose)

                if not function_call_result.parts:
                    raise RuntimeError(
                        f"Function call {function_call.name} returned no parts"
                    )
                if function_call_result.parts[0].function_response is None:
                    raise RuntimeError(
                        f"Function call {function_call.name} returned no function_response"
                    )
                if function_call_result.parts[0].function_response.response is None:
                    raise RuntimeError(
                        f"Function call {function_call.name} returned a None response payload"
                    )

                function_results.append(function_call_result.parts[0])

                if args.verbose:
                    print(
                        f"-> {function_call_result.parts[0].function_response.response}")

            messages.append(types.Content(role="user", parts=function_results))
            continue

        # No function call => final text response from the model.
        print(f"Response: \n{response.text}")
        break

    else:
        print(
            f"Error: agent did not produce a final response within {max_iterations} iterations."
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
