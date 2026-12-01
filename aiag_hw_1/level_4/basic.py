from dataclasses import dataclass

from tools import (
    BASIC_EXPECTED,
    BASIC_QUESTION,
    BASIC_SYSTEM,
    BASIC_TOOLS,
    assistant_message,
    run_tool_call,
    tool_message,
)


@dataclass
class LoopResult:
    answer: str
    tool_results: list[dict]
    iterations: int


def run(client, model: str) -> LoopResult:
    messages = [
        {"role": "system", "content": BASIC_SYSTEM},
        {"role": "user", "content": BASIC_QUESTION},
    ]
    response = client.chat.completions.create(
        model=model, messages=messages, tools=BASIC_TOOLS, tool_choice="auto"
    )
    response_message = response.choices[0].message
    tool_calls = response_message.tool_calls or []
    if not tool_calls:
        raise RuntimeError(f"Model answered without the tool: {response_message.content}")

    tool_results = []
    messages.append(assistant_message(response_message))
    for tool_call in tool_calls:
        result = run_tool_call(tool_call)
        tool_results.append(result)
        messages.append(tool_message(tool_call, result))

    second = client.chat.completions.create(model=model, messages=messages)
    answer = second.choices[0].message.content
    if not answer:
        raise RuntimeError("Model returned an empty answer")
    return LoopResult(answer=answer, tool_results=tool_results, iterations=2)
