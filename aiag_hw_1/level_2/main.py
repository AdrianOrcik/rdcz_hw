import os
import json
import operator
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

MAX_ITERATIONS = 5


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


def add_vat(amount: float, rate: float):
    if rate < 0:
        raise ValueError(f"VAT rate must be non-negative, got {rate}")
    vat = amount * rate
    return {"net": amount, "rate": rate, "vat": vat, "gross": amount + vat}


TOOLS = {
    "calculate": calculate,
    "add_vat": add_vat,
}

tools = [
    {
        "type": "function",
        "function": {
            "name": "calculate",
            "description": "Perform an arithmetic operation on two numbers. Use this for every arithmetic step.",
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
    },
    {
        "type": "function",
        "function": {
            "name": "add_vat",
            "description": "Add VAT to a net amount. rate is a fraction, so 20% is 0.20.",
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {"type": "number", "description": "Net amount before VAT"},
                    "rate": {
                        "type": "number",
                        "description": "VAT rate as a fraction, for example 0.20 for 20%",
                    },
                },
                "required": ["amount", "rate"],
            },
        },
    },
]


def run_tool_call(tool_call):
    name = tool_call.function.name
    if name not in TOOLS:
        raise ValueError(f"Unknown tool: {name}")
    args = json.loads(tool_call.function.arguments)
    result = TOOLS[name](**args)
    print(f"Tool call: {name}({args}) -> {result}")
    return result


def ask(question: str) -> str:
    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful assistant. Never compute from memory. "
                "Use the calculate tool for every arithmetic step. "
                "Use the add_vat tool whenever VAT is required, and pass it the calculate result. "
                "The final answer must include both tool results."
            ),
        },
        {"role": "user", "content": question},
    ]

    for iteration in range(1, MAX_ITERATIONS + 1):
        print(f"--- Iteration {iteration} ---")
        response = client.chat.completions.create(
            model=MODEL, messages=messages, tools=tools, tool_choice="auto"
        )
        response_message = response.choices[0].message
        tool_calls = response_message.tool_calls or []
        if not tool_calls:
            if not response_message.content:
                raise RuntimeError("Model returned an empty answer")
            return response_message.content

        print(f"Tool calls in this reply: {len(tool_calls)}")
        messages.append(
            {
                "role": "assistant",
                "content": response_message.content,
                "tool_calls": [
                    {
                        "id": tool_call.id,
                        "type": "function",
                        "function": {
                            "name": tool_call.function.name,
                            "arguments": tool_call.function.arguments,
                        },
                    }
                    for tool_call in tool_calls
                ],
            }
        )
        for tool_call in tool_calls:
            result = run_tool_call(tool_call)
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result),
                }
            )

    raise RuntimeError(f"Hit iteration limit ({MAX_ITERATIONS}) without a final answer")


answer = ask("Calculate 1200 multiplied by 35, then add 20% VAT to that result.")
print("--- Response text: ---")
print(answer)
