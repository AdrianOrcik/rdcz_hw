import json
import operator

OPERATIONS = {
    "add": operator.add,
    "subtract": operator.sub,
    "multiply": operator.mul,
    "divide": operator.truediv,
}

BASIC_QUESTION = "What is 7821 multiplied by 1287?"
BASIC_EXPECTED = 7821 * 1287
ADVANCED_QUESTION = "Calculate 1200 multiplied by 35, then add 20% VAT to that result."
ADVANCED_NET = 1200 * 35
ADVANCED_GROSS = ADVANCED_NET * 1.20

BASIC_SYSTEM = (
    "You are a helpful assistant. Always use the calculate tool for arithmetic, "
    "never compute from memory. The final answer must include the tool result as a plain integer."
)
ADVANCED_SYSTEM = (
    "You are a helpful assistant. Never compute from memory. "
    "Use the calculate tool for every arithmetic step. "
    "Use the add_vat tool whenever VAT is required, and pass it the calculate result. "
    "The final answer must include both tool results as plain integers."
)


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

CALCULATE_TOOL = {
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
}

ADD_VAT_TOOL = {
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
}

BASIC_TOOLS = [CALCULATE_TOOL]
ADVANCED_TOOLS = [CALCULATE_TOOL, ADD_VAT_TOOL]


def run_tool_call(tool_call):
    name = tool_call.function.name
    if name not in TOOLS:
        raise ValueError(f"Unknown tool: {name}")
    args = json.loads(tool_call.function.arguments)
    result = TOOLS[name](**args)
    print(f"Tool call: {name}({args}) -> {result}")
    return result


def tool_message(tool_call, result):
    return {"role": "tool", "tool_call_id": tool_call.id, "content": json.dumps(result)}


def assistant_message(response_message):
    return {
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
            for tool_call in response_message.tool_calls
        ],
    }


def contains_number(answer: str, number: float) -> bool:
    if not answer:
        return False
    normalized = answer.replace(",", "").replace(" ", "").replace("_", "")
    return str(int(number)) in normalized
