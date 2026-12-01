"""xAI Grok through the OpenAI SDK. Same tool message shape, different base_url.

The lesson uses GROK_API_KEY. LiteLLM in the course uses XAI_API_KEY. Either key works.
"""

import json
import os

from openai import OpenAI

from calculator import SYSTEM_PROMPT, ProviderResult, call_calculate, print_standalone

NAME = "grok"
REQUIRED_ENV = ["GROK_API_KEY or XAI_API_KEY", "GROK_MODEL"]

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
    missing = []
    if not (os.environ.get("GROK_API_KEY") or os.environ.get("XAI_API_KEY")):
        missing.append("GROK_API_KEY or XAI_API_KEY")
    if not os.environ.get("GROK_MODEL"):
        missing.append("GROK_MODEL")
    return missing


def run(question: str) -> ProviderResult:
    api_key = os.environ.get("GROK_API_KEY") or os.environ.get("XAI_API_KEY")
    if not api_key:
        raise RuntimeError("Missing GROK_API_KEY or XAI_API_KEY")
    client = OpenAI(base_url="https://api.x.ai/v1", api_key=api_key)
    model = os.environ["GROK_MODEL"]
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question},
    ]
    response = client.chat.completions.create(
        model=model, messages=messages, tools=TOOLS, tool_choice="auto"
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
        {"role": "tool", "tool_call_id": tool_call.id, "content": json.dumps(result)}
    )
    second = client.chat.completions.create(model=model, messages=messages)
    answer = second.choices[0].message.content
    if not answer:
        raise RuntimeError("Model returned an empty answer")
    return ProviderResult(answer=answer, tool_results=[result])


if __name__ == "__main__":
    from dotenv import load_dotenv

    from calculator import QUESTION

    load_dotenv()
    print_standalone(run(QUESTION))
