"""Cursor local agent. The SDK calls calculate itself, so this script does not make a second model request."""

import os
from pathlib import Path

from cursor_sdk import Agent, AgentOptions, CustomTool, LocalAgentOptions

from calculator import SYSTEM_PROMPT, ProviderResult, call_calculate, print_standalone

NAME = "cursor"
REQUIRED_ENV = ["CURSOR_API_KEY", "CURSOR_MODEL"]
LEVEL_DIR = Path(__file__).resolve().parents[1]


def missing_env() -> list[str]:
    return [name for name in REQUIRED_ENV if not os.environ.get(name)]


def run(question: str) -> ProviderResult:
    tool_results: list[dict] = []

    def execute(args, _context):
        result = call_calculate(dict(args))
        tool_results.append(result)
        return result

    prompt = Agent.prompt(
        f"{SYSTEM_PROMPT}\n\n{question}",
        AgentOptions(
            model=os.environ["CURSOR_MODEL"],
            api_key=os.environ["CURSOR_API_KEY"],
            # An empty tools list offers no tools at all, including custom ones.
            # "mcp" keeps calculate and leaves built-in file and shell tools off.
            tools=["mcp"],
            local=LocalAgentOptions(
                cwd=LEVEL_DIR,
                setting_sources=[],
                custom_tools={
                    "calculate": CustomTool(
                        description="Perform an arithmetic operation on two numbers.",
                        input_schema={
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
                        execute=execute,
                    )
                },
            ),
        ),
    )
    if not tool_results:
        raise RuntimeError(f"Model answered without the tool: {prompt.result}")
    if not prompt.result:
        raise RuntimeError("Model returned an empty answer")
    return ProviderResult(answer=prompt.result, tool_results=tool_results)


if __name__ == "__main__":
    from dotenv import load_dotenv

    from calculator import QUESTION

    load_dotenv()
    print_standalone(run(QUESTION))
