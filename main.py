import argparse
import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

from functions.call_function import available_functions, call_function
from prompts import system_prompt


def main():
    """Entry point for the CLI coding agent.

    Drives a multi-turn conversation with a Gemini model that is allowed to
    call a set of local helper functions (e.g. file system and code
    execution tools). The agent loops, feeding the model back any tool
    results, until the model produces a final plain-text answer or the
    iteration cap is reached.

    Parameters:
        None. All input is read from CLI arguments:
          - ``user_prompt`` (positional, required): the natural-language
            request from the user (e.g. a bug report to fix).
          - ``--verbose`` (optional flag): when set, prints the user
            prompt, token usage stats, and each tool's raw response for
            easier debugging.

    Returns:
        None. The function prints the model's final response to stdout.
        If the model fails to reach a final response within
        ``max_iterations`` turns, the process exits with status code 1.

    Raises:
        RuntimeError: If the model response is missing usage metadata or
            if any tool call returns a malformed/empty result.
    """
    # -------------------------------------------------------------------------
    # Setup: load environment, configure the Gemini client, and parse CLI args
    # -------------------------------------------------------------------------
    load_dotenv()

    # Read the API key from the environment (.env is loaded above) and
    # instantiate the Gemini client used for all model calls in this run.
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    model = "gemini-2.5-flash"

    # Configure the command-line interface. We accept a single positional
    # user prompt and an optional --verbose flag for diagnostic output.
    parser = argparse.ArgumentParser(description="Chatbot.")
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    args = parser.parse_args()

    # -------------------------------------------------------------------------
    # Initialize the conversation with the user's prompt as the first turn
    # -------------------------------------------------------------------------
    messages: list[types.Content] = [
        # Seed the chat history with the user's request. The list grows as
        # the model replies (text or tool calls) and as we append tool
        # results, giving the model full context on every iteration.
        types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
    ]

    # -------------------------------------------------------------------------
    # Agent loop: repeatedly call the model, dispatch tool calls, and feed
    # results back until a final text response is produced.
    # -------------------------------------------------------------------------
    # Safety cap to prevent infinite loops when the model keeps calling
    # tools without ever returning a final answer.
    max_iterations = 20
    for _ in range(max_iterations):
        # Send the current conversation (messages) to the model along with
        # the system prompt and the available tool definitions. The model
        # will either request one or more function calls or return text.
        response = client.models.generate_content(
            model=model,
            contents=messages,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                # temperature=0,
                tools=[available_functions],
            ),
        )

        # -------------------------------------------------------------------------
        # Token usage reporting (verbose only) and validation
        # -------------------------------------------------------------------------
        if response.usage_metadata is not None:
            if args.verbose:
                # Surface prompt/response token counts to help track
                # API consumption when debugging.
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
            # Usage metadata is expected on every response; absence
            # indicates an unexpected API state we should fail fast on.
            raise RuntimeError("Response does not contain usage metadata.")

        # -------------------------------------------------------------------------
        # Persist the model's turn(s) to the conversation history
        # -------------------------------------------------------------------------
        # Append every candidate's content to the conversation history so the
        # model can see its own prior turns (text and/or tool calls) in
        # subsequent iterations.
        if response.candidates:
            for candidate in response.candidates:
                # Guard against None content (can occur on filtered/blocked
                # responses) to avoid corrupting the message list.
                if candidate.content is not None:
                    messages.append(candidate.content)

        # -------------------------------------------------------------------------
        # Tool-call branch: execute requested functions and feed results back
        # -------------------------------------------------------------------------
        if response.function_calls:
            # Add the model's tool-call turn before sending tool results back.
            if response.candidates and response.candidates[0].content is not None:
                messages.append(response.candidates[0].content)

            # Collect the results of every tool call the model requested
            # so they can be returned together in a single "user" turn.
            function_results: list[types.Part] = []
            for function_call in response.function_calls:
                # Dispatch to the registered function for this call.
                # `verbose` propagates so tools can print their own debug info.
                function_call_result = call_function(
                    function_call, verbose=args.verbose)

                # --- Defensive validation of the tool result shape ---
                # The SDK contract is that the result has at least one
                # Part wrapping a function_response with a non-None
                # response payload. Anything else is a programmer error
                # in the tool implementation that we surface immediately.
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

                # Keep only the first Part from each call's result,
                # which is the convention used by call_function().
                function_results.append(function_call_result.parts[0])

                if args.verbose:
                    # Echo the raw tool response for easier debugging.
                    print(
                        f"-> {function_call_result.parts[0].function_response.response}")

            # Append the tool results as a "user" turn (the SDK convention
            # is that function responses are sent back under the user role)
            # and continue the loop so the model can react to them.
            messages.append(types.Content(role="user", parts=function_results))
            continue

        # -------------------------------------------------------------------------
        # Final-answer branch: no function calls means the model is done
        # -------------------------------------------------------------------------
        # No function call => final text response from the model.
        print(f"Response: \n{response.text}")
        break

    # -------------------------------------------------------------------------
    # Loop exhausted without a final answer: report and exit non-zero
    # -------------------------------------------------------------------------
    # The `else` on a `for` loop runs only if the loop completed without
    # `break`, i.e. we hit the iteration cap without a final response.
    else:
        print(
            f"Error: agent did not produce a final response within {max_iterations} iterations."
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
