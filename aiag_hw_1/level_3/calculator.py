import operator
from dataclasses import dataclass


OPERATIONS = {
    "add": operator.add,
    "subtract": operator.sub,
    "multiply": operator.mul,
    "divide": operator.truediv,
}

QUESTION = "What is 7821 multiplied by 1287?"
EXPECTED = 7821 * 1287
SYSTEM_PROMPT = (
    "You are a helpful assistant. Always use the calculate tool for arithmetic, "
    "never compute from memory. The final answer must include the tool result as a plain integer."
)


@dataclass
class ProviderResult:
    answer: str
    tool_results: list[dict]


def calculate(a: float, b: float, operation: str):
    if operation not in OPERATIONS:
        raise ValueError(f"Unknown operation: {operation}")
    return {"result": OPERATIONS[operation](a, b)}


def call_calculate(args: dict) -> dict:
    result = calculate(a=args["a"], b=args["b"], operation=args["operation"])
    print(f"Tool call: calculate({args}) -> {result}")
    return result


def print_standalone(result: ProviderResult) -> None:
    print("--- Response text: ---")
    print(result.answer)
