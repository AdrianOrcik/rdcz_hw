"""Unsloth Studio, a local OpenAI-compatible server. Base URL comes from the environment."""

import json
import os

from openai import OpenAI

from calculator import SYSTEM_PROMPT, ProviderResult, call_calculate, print_standalone

NAME = "unsloth"
REQUIRED_ENV = ["UNSLOTH_API_KEY", "UNSLOTH_BASE_URL", "UNSLOTH_MODEL"]

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Perform an arithmetic operation on two numbers.",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {"type": "number", "description": "First operand"},
                    "b": {"type": "number", "description": "Second operand"},
                    "operation": {
                        "type": "string",
                        "enum": ["add", "subtract", "multiply", "divide"],
                        "description": "Operation to apply: a <operation> b",
                    },
                },
                "required": ["a", "b", "operation"],
            },
        },
    }
]


def missing_env() -> list[str]:
    return [name for name in REQUIRED_ENV if not os.environ.get(name)]


def run(question: str) -> ProviderResult:
    client = OpenAI(
        base_url=os.environ["UNSLOTH_BASE_URL"],
        api_key=os.environ["UNSLOTH_API_KEY"],
    )
    model = os.environ["UNSLOTH_MODEL"]
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        tools=TOOLS,
        tool_choice="auto",
        max_tokens=8192,
    )
    message = response.choices[0].message
    tool_calls = message.tool_calls or []
    if not tool_calls:
        raise RuntimeError(f"Model answered without the tool: {message.content}")

    tool_call = tool_calls[0]
    args = json.loads(tool_call.function.arguments)
    result = call_calculate(args)
    messages.append(
        {
            "role": "assistant",
            "tool_calls": [
                {
                    "id": tool_call.id,
                    "type": "function",
                    "function": {
                        "name": tool_call.function.name,
                        "arguments": tool_call.function.arguments,
                    },
                }
            ],
        }
    )
    messages.append(
        {
            "role": "tool",
            "tool_call_id": tool_call.id,
            "name": tool_call.function.name,
            "content": json.dumps(result),
        }
    )
    second = client.chat.completions.create(
        model=model,
        messages=messages,
        tools=TOOLS,
        tool_choice="auto",
        max_tokens=8192,
    )
    answer = second.choices[0].message.content
    if not answer:
        raise RuntimeError("Model returned an empty answer")
    return ProviderResult(answer=answer, tool_results=[result])


if __name__ == "__main__":
    from dotenv import load_dotenv

    from calculator import QUESTION

    load_dotenv()
    print_standalone(run(QUESTION))
