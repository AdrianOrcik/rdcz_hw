# Assignment

Write a Python script that calls an LLM API, uses a tool (for example a calculation function), and returns the result to the LLM.

Do the levels in order. Start the next level only after the previous one. Submit your own script, not a finished solution from the course.

Never put a key in code or in git. Read it from the environment.

## Level 1 — Basic, OpenAI only

Required. One Python script.

- Call the OpenAI Chat Completions API. Key `OPENAI_API_KEY`, model `gpt-4o-mini`. Both come from the environment.
- Offer one tool: a calculation function (for example `calculate`).
- When the model calls the tool, run it and return the result to the model with a second call.
- Print the final text answer.
- The question must need the calculation. The model must not do it from memory.

Done when the script, for one arithmetic question, prints an answer that matches the tool result.

## Level 2 — Advanced, still OpenAI only

Builds on Level 1. Same client and key.

- Loop: call the model again until the reply has no tool calls, or until you hit an iteration limit.
- At least two tools. The second is local and needs no other API (for example VAT on an amount).
- In one reply, handle every tool call, not only the first.
- The test question needs at least two steps (a calculation, then the second tool).

Done when the log shows more than one iteration and the final sentence uses both results.

## Level 3 — Other providers, one at a time

After Level 1. The same basic task, a different provider. Do not mix this into the OpenAI script. Each item is its own run.

- Anthropic (Claude), `ANTHROPIC_API_KEY`, model `claude-sonnet-4-5`
- Google Gemini, `GEMINI_API_KEY`, model `gemini-2.5-flash`
- xAI Grok. Lesson `04_grok` uses `GROK_API_KEY`. The LiteLLM lesson in the course uses `XAI_API_KEY`.
- OpenRouter, `OPENROUTER_API_KEY`, one key and many models, including the free Gemma model
- Hugging Face, `HF_TOKEN`
- Cerebras, `CEREBRAS_API_KEY`
- Unsloth Studio, `UNSLOTH_API_KEY`, a local app, key from its Settings

Done for a provider when the same basic scenario returns an answer through its API. They do not all have to be done at once.

## Level 4 — LiteLLM gateway

After at least one provider from Level 3. The model is the proxy in lesson `11_litellm`, not the in-process library from `12_react_agent`.

- The script still speaks the OpenAI format, but to one HTTP endpoint of the proxy.
- The provider does not change by rewriting the client. It changes by the alias in the `model` field.
- Provider keys live on the proxy, not copied into every script.
- The basic loop from Level 1 and the advanced loop from Level 2 both pass against at least two aliases.

Done when both loops finish against two different aliases without changing the tool code.
