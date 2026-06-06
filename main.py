import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from functions.call_function import available_functions, call_function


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

    response = client.models.generate_content(
        model=model,
        contents=messages,
        config=types.GenerateContentConfig(system_instruction=system_prompt,
                                           temperature=0,
                                           tools=[available_functions])
    )

    if response.usage_metadata is not None:
        if args.verbose:
            print("User prompt: {}".format(args.user_prompt))
            print("Prompt tokens: {}".format(
                response.usage_metadata.prompt_token_count))
            print("Response tokens: {}".format(
                response.usage_metadata.candidates_token_count))
    else:
        raise RuntimeError("Response does not contain usage metadata.")
    if response.function_calls:
        # Add the model's tool-call turn before sending tool results back.
        if response.candidates and response.candidates[0].content is not None:
            messages.append(response.candidates[0].content)

        for function_call in response.function_calls:
            call_args = dict(function_call.args or {})
            if function_call.name == "get_files_info":
                call_args.setdefault("directory", ".")
            print(f"Calling function: {function_call.name}({call_args})")

            function_result = call_function(
                function_name=function_call.name,
                function_args=call_args,
                working_directory=".",
            )

            messages.append(
                types.Content(
                    role="tool",
                    parts=[
                        types.Part.from_function_response(
                            name=function_call.name,
                            response={"result": function_result},
                        )
                    ],
                )
            )

        final_response = client.models.generate_content(
            model=model,
            contents=messages,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0,
                tools=[available_functions],
            ),
        )

        # Keep going while the model keeps emitting function calls; the
        # function results are already in `messages`.
        max_iterations = 8
        iterations = 0
        current = final_response
        while current.function_calls and iterations < max_iterations:
            iterations += 1
            if current.candidates and current.candidates[0].content is not None:
                messages.append(current.candidates[0].content)

            for function_call in current.function_calls:
                call_args = dict(function_call.args or {})
                if function_call.name == "get_files_info":
                    call_args.setdefault("directory", ".")
                print(f"Calling function: {function_call.name}({call_args})")

                function_result = call_function(
                    function_name=function_call.name,
                    function_args=call_args,
                    working_directory=".",
                )

                messages.append(
                    types.Content(
                        role="tool",
                        parts=[
                            types.Part.from_function_response(
                                name=function_call.name,
                                response={"result": function_result},
                            )
                        ],
                    )
                )

            current = client.models.generate_content(
                model=model,
                contents=messages,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=0,
                    tools=[available_functions],
                ),
            )

        final_text = current.text
        if final_text is None:
            # Model never produced text; surface the last tool result instead.
            for msg in reversed(messages):
                if msg.role == "tool" and msg.parts:
                    for part in msg.parts:
                        fn_resp = getattr(part, "function_response", None)
                        if fn_resp is not None:
                            result = getattr(fn_resp, "response", None)
                            if isinstance(result, dict) and "result" in result:
                                final_text = str(result["result"])
                                break
                    if final_text is not None:
                        break

        print(f"Response: \n{final_text}")
    else:
        print(f"Response: \n{response.text}")


if __name__ == "__main__":
    main()
