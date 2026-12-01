from basic import LoopResult
from tools import (
    ADVANCED_QUESTION,
    ADVANCED_SYSTEM,
    ADVANCED_TOOLS,
    assistant_message,
    run_tool_call,
    tool_message,
)

MAX_ITERATIONS = 5


def run(client, model: str) -> LoopResult:
    messages = [
        {"role": "system", "content": ADVANCED_SYSTEM},
        {"role": "user", "content": ADVANCED_QUESTION},
    ]
    tool_results = []

    for iteration in range(1, MAX_ITERATIONS + 1):
        print(f"--- Iteration {iteration} ---")
        response = client.chat.completions.create(
            model=model, messages=messages, tools=ADVANCED_TOOLS, tool_choice="auto"
        )
        response_message = response.choices[0].message
        tool_calls = response_message.tool_calls or []
        if not tool_calls:
            if not response_message.content:
                raise RuntimeError("Model returned an empty answer")
            return LoopResult(
                answer=response_message.content,
                tool_results=tool_results,
                iterations=iteration,
            )

        print(f"Tool calls in this reply: {len(tool_calls)}")
        messages.append(assistant_message(response_message))
        for tool_call in tool_calls:
            result = run_tool_call(tool_call)
            tool_results.append(result)
            messages.append(tool_message(tool_call, result))

    raise RuntimeError(f"Hit iteration limit ({MAX_ITERATIONS}) without a final answer")
