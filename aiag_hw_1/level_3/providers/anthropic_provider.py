"""Anthropic Messages API. A tool call is a tool_use block. The result goes back as a user tool_result block."""

import json
import os

import anthropic

from calculator import SYSTEM_PROMPT, ProviderResult, call_calculate, print_standalone

NAME = "anthropic"
REQUIRED_ENV = ["ANTHROPIC_API_KEY", "ANTHROPIC_MODEL"]

TOOLS = [
    {
        "name": "calculate",
        "description": "Perform an arithmetic operation on two numbers.",
        "input_schema": {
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
    }
]


def missing_env() -> list[str]:
    return [name for name in REQUIRED_ENV if not os.environ.get(name)]


def _text(response) -> str:
    return "".join(block.text for block in response.content if getattr(block, "type", None) == "text")


def run(question: str) -> ProviderResult:
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    model = os.environ["ANTHROPIC_MODEL"]
    messages = [{"role": "user", "content": question}]
    response = client.messages.create(
        model=model,
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=messages,
        tools=TOOLS,
        tool_choice={"type": "auto"},
    )
    tool_use = next((block for block in response.content if block.type == "tool_use"), None)
    if tool_use is None:
        raise RuntimeError(f"Model answered without the tool: {_text(response)}")

    result = call_calculate(dict(tool_use.input))
    messages.append({"role": "assistant", "content": response.content})
    messages.append(
        {
            "role": "user",
            "content": [
                {
                    "type": "tool_result",
                    "tool_use_id": tool_use.id,
                    "content": json.dumps(result),
                }
            ],
        }
    )
    second = client.messages.create(
        model=model,
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=messages,
    )
    answer = _text(second)
    if not answer:
        raise RuntimeError("Model returned an empty answer")
    return ProviderResult(answer=answer, tool_results=[result])


if __name__ == "__main__":
    from dotenv import load_dotenv

    from calculator import QUESTION

    load_dotenv()
    print_standalone(run(QUESTION))
