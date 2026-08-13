import argparse
import json
import os
from typing import cast

from dotenv import load_dotenv
from openai import OpenAI
from openai.types.chat import (
    ChatCompletionMessageFunctionToolCall,
    ChatCompletionMessageParam,
    ChatCompletionToolUnionParam,
)

from call_function import available_functions, call_function
from config import SYSTEM_PROMPT


def main():
    load_dotenv()
    api_key = os.environ.get("API_KEY")
    base_url = os.environ.get("BASE_URL")
    model_name = os.environ.get("MODEL_NAME")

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

    for iteration in range(20):
        # Call the model with the current history
        response = client.chat.completions.create(
            model=model_name,
            messages=messages,
            tools=cast(list[ChatCompletionToolUnionParam], available_functions),
        )

        if response.usage is not None:
            if args.verbose:
                print(f"--- Iteration {iteration + 1} ---")
                print(f"Prompt tokens: {response.usage.prompt_tokens}")
                print(f"Response tokens: {response.usage.completion_tokens}")

        # Get the model's response
        message = response.choices[0].message
        
        # 2. Append the assistant's message to the history
        # This includes the content AND the tool_calls if any
        messages.append(message)

        # 3. Check if the model wants to use tools or give a final answer
        if message.tool_calls:
            # The model wants to use tools, so we process them
            for tool_call in message.tool_calls:
                if tool_call.type != "function":
                    continue
                
                if args.verbose:
                    print(f" - Calling function: {tool_call.function.name}")

                # Execute the tool
                result_dict = call_function(tool_call, args.verbose)
                
                # Ensure we got a valid content string
                content = result_dict.get("content")
                if content is None:
                    raise RuntimeError(f"Empty function response for {tool_call.function.name}")

                # 4. Append the tool result to history
                # It MUST match the tool_call_id provided by the model
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(content)
                })
            
            # After processing all tool calls for this turn, the loop continues 
            # and we call the model again with the new results in 'messages'.
            continue

        else:
            # 5. No tool calls? This is the final response.
            if message.content:
                print(f"\nFinal response:\n{message.content}")
                return # Exit the function successfully
            else:
                # Edge case where model provides nothing (rare)
                raise RuntimeError("Response looks to be empty.")

    # 6. If the loop finishes without a 'return', we hit the limit
    print("\nError: Maximum iterations reached. The agent failed to reach a final answer.")
    exit(1)


if __name__ == "__main__":
    main()