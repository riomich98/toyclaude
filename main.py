import argparse
import json
import os
from typing import cast

from dotenv import load_dotenv
from openai import OpenAI
from openai.types.chat import (
    ChatCompletionMessageFunctionToolCall,  # Correct SDK v1 name
    ChatCompletionMessageParam,
    ChatCompletionToolUnionParam,
)

from call_function import available_functions, call_function
from config import SYSTEM_PROMPT


def main():
    load_dotenv()
    api_key = os.environ.get("API_KEY", "")
    base_url = os.environ.get("BASE_URL", "http://127.0.0.1:1234/v1")
    model_name = os.environ.get("MODEL_NAME", "local-model")

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    client = OpenAI(
        base_url=base_url,
        api_key=api_key,
    )

    messages: list[ChatCompletionMessageParam] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": args.user_prompt},
    ]

    response = client.chat.completions.create(
        model=model_name,
        messages=messages,
        tools=cast(list[ChatCompletionToolUnionParam], available_functions),
    )

    if response.usage is not None:
        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage.prompt_tokens}")
            print(f"Response tokens: {response.usage.completion_tokens}")

    message = response.choices[0].message

    if message.tool_calls:
        for tool_call in message.tool_calls:
            if tool_call.type != "function":
                continue
            result_message = call_function(tool_call, args.verbose)
            if not result_message.get("content"):
                raise RuntimeError(f"Empty function response for {tool_call.function.name}")
            if args.verbose:
                 print(result_message['content'])

    elif message.content:
        print(f"Response: \n{message.content}")

    else:
        raise RuntimeError("Response looks to be empty.")


if __name__ == "__main__":
    main()
