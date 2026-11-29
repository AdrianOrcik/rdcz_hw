import os
import json
import operator
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


def require_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"Missing environment variable {name}. Set it in .env.")
    return value


client = OpenAI(api_key=require_env("OPENAI_API_KEY"))
MODEL = require_env("OPENAI_MODEL")

OPERATIONS = {
    "add": operator.add,
    "subtract": operator.sub,
    "multiply": operator.mul,
    "divide": operator.truediv,
}


def calculate(a: float, b: float, operation: str):
    if operation not in OPERATIONS:
        raise ValueError(f"Unknown operation: {operation}")
    return {"result": OPERATIONS[operation](a, b)}


tools = [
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
                        "enum": list(OPERATIONS),
                        "description": "Operation to apply: a <operation> b",
                    },
                },
                "required": ["a", "b", "operation"],
            },
        },
    }
]


def run_tool_call(tool_call):
    if tool_call.function.name != "calculate":
        raise ValueError(f"Unknown tool: {tool_call.function.name}")
    args = json.loads(tool_call.function.arguments)
    result = calculate(**args)
    print(f"Tool call: calculate({args}) -> {result}")
    return result


def ask(question: str) -> str:
    messages = [
        {
            "role": "system",
            "content": "You are a helpful assistant. Always use the calculate tool for arithmetic, never compute from memory.",
        },
        {"role": "user", "content": question},
    ]

    response = client.chat.completions.create(
        model=MODEL, messages=messages, tools=tools, tool_choice="auto"
    )
    response_message = response.choices[0].message
    if not response_message.tool_calls:
        raise RuntimeError(f"Model answered without the tool: {response_message.content}")

    tool_call = response_message.tool_calls[0]
    result = run_tool_call(tool_call)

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

    second_response = client.chat.completions.create(model=MODEL, messages=messages)
    return second_response.choices[0].message.content


answer = ask("What is 7821 multiplied by 1287?")
print("--- Response text: ---")
print(answer)
