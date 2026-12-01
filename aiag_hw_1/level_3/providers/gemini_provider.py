"""Gemini generateContent. A tool call is a function_call part. The result goes back as a function_response part.

Automatic function calling is off so this script runs the tool and makes the second call itself.
"""

import os

from google import genai
from google.genai import types

from calculator import SYSTEM_PROMPT, ProviderResult, call_calculate, print_standalone

NAME = "gemini"
REQUIRED_ENV = ["GEMINI_API_KEY", "GEMINI_MODEL"]

TOOLS = [
    types.Tool(
        function_declarations=[
            types.FunctionDeclaration(
                name="calculate",
                description="Perform an arithmetic operation on two numbers.",
                parameters={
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
            )
        ]
    )
]


def missing_env() -> list[str]:
    return [name for name in REQUIRED_ENV if not os.environ.get(name)]


def run(question: str) -> ProviderResult:
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    model = os.environ["GEMINI_MODEL"]
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        tools=TOOLS,
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
    )
    contents = [types.Content(role="user", parts=[types.Part(text=question)])]
    response = client.models.generate_content(model=model, contents=contents, config=config)
    parts = response.candidates[0].content.parts or []
    function_call = next(
        (part.function_call for part in parts if part.function_call and part.function_call.name),
        None,
    )
    if function_call is None:
        raise RuntimeError(f"Model answered without the tool: {response.text}")

    result = call_calculate(dict(function_call.args))
    contents.append(response.candidates[0].content)
    contents.append(
        types.Content(
            role="user",
            parts=[
                types.Part.from_function_response(
                    name=function_call.name,
                    response=result,
                )
            ],
        )
    )
    second = client.models.generate_content(model=model, contents=contents, config=config)
    if not second.text:
        raise RuntimeError("Model returned an empty answer")
    return ProviderResult(answer=second.text, tool_results=[result])


if __name__ == "__main__":
    from dotenv import load_dotenv

    from calculator import QUESTION

    load_dotenv()
    print_standalone(run(QUESTION))
