# AIAG homework 1

A Python script calls an LLM, the model uses a local tool, and the script returns that result to the model. Keys come from the environment only, never from code or git. Each level is its own `uv` project on Python 3.12. The assignment is in [assignment.md](assignment.md).

This checkout does not run out of the box. API keys live only in local `.env` files and are not in git, so levels 1–3 need those keys before anything will call a provider. Level 4 also calls a LiteLLM proxy that I host locally at `http://localhost:4000` (lesson `11_litellm`). That proxy, its aliases, and the provider keys on it are outside this repo, so level 4 cannot be started from this checkout alone.

The shared test is `7821 * 1287 = 10065627`. The number is large on purpose so the model does not answer from memory. Level 2 and the advanced half of level 4 add a second step: `1200 * 35 = 42000`, then 20% VAT, `gross = 50400`.

## Level 1 — OpenAI, one tool

[level_1/main.py](level_1/main.py) calls the OpenAI Chat Completions API through the `openai` SDK. The model is `gpt-4o-mini` from `OPENAI_MODEL`. The only tool is `calculate` (add, subtract, multiply, divide). The script makes two calls: the first lets the model call the tool, the second sends the result back and prints the final sentence.

```bash
cd level_1
cp .env.example .env   # OPENAI_API_KEY, OPENAI_MODEL
uv sync
uv run main.py
```

Done when the sentence for `What is 7821 multiplied by 1287?` contains `10065627`. Details: [level_1/README.md](level_1/README.md).

## Level 2 — OpenAI, a loop and two tools

[level_2/main.py](level_2/main.py) uses the same client and key. The loop calls the model again until the reply has no tool calls, at most 5 times. One reply handles every tool call. The second tool is local `add_vat` and needs no other API.

```bash
cd level_2
cp .env.example .env
uv sync
uv run main.py
```

Done when the log shows more than one iteration and the final sentence for `Calculate 1200 multiplied by 35, then add 20% VAT to that result.` contains both `42000` and `50400`. Details: [level_2/README.md](level_2/README.md).

## Level 3 — another provider, one run at a time

The same basic scenario as level 1, but each provider has its own script under [level_3/providers/](level_3/providers). Nothing is mixed into the level 1 OpenAI script. The runner is [level_3/main.py](level_3/main.py).

Native SDKs:

| Provider | Script | Package |
| --- | --- | --- |
| OpenAI | `providers/openai_provider.py` | `openai` |
| Anthropic Messages | `providers/anthropic_provider.py` | `anthropic` |
| Google Gemini | `providers/gemini_provider.py` | `google-genai` |
| Cursor agent | `providers/cursor_provider.py` | `cursor-sdk` |

Cursor is not in the assignment. It is an extra local agent through `cursor-sdk`.

OpenAI SDK with a different `base_url`:

| Provider | Script | Auth |
| --- | --- | --- |
| xAI Grok | `providers/grok_provider.py` | `GROK_API_KEY` or `XAI_API_KEY` |
| OpenRouter | `providers/openrouter_provider.py` | `OPENROUTER_API_KEY` |
| Hugging Face router | `providers/huggingface_provider.py` | `HF_TOKEN` |
| Cerebras | `providers/cerebras_provider.py` | `CEREBRAS_API_KEY` |
| Unsloth Studio | `providers/unsloth_provider.py` | `UNSLOTH_API_KEY`, local `http://localhost:8888/v1` |

```bash
cd level_3
cp .env.example .env
uv sync
uv run main.py --list
uv run main.py --check
uv run main.py --only anthropic gemini
```

`PASS` means `calculate` returned `10065627` and that number is in the answer. A missing key is `SKIP` under `--check` and `FAIL` under `--only`. Exit code `1` means a selected provider failed. Exact commands: [level_3/README.md](level_3/README.md) and [level_3/help.md](level_3/help.md).

## Level 4 — LiteLLM proxy

[level_4/main.py](level_4/main.py) uses one OpenAI client against `http://localhost:4000`. The format stays Chat Completions. The provider does not change by rewriting the client. It changes by the alias in the `model` field: `openai-gpt-4o-mini` and `gemini-flash`. Both loops share [level_4/tools.py](level_4/tools.py). Provider keys live on the proxy. This script only has `LITELLM_API_KEY` and `LITELLM_BASE_URL`.

The proxy is not in this repo. Start it first (the local stack from lesson `11_litellm`). Its aliases point at `openai/gpt-4o-mini` and `gemini/gemini-3.5-flash-lite`.

```bash
cd level_4
cp .env.example .env   # LITELLM_API_KEY = the proxy key
uv sync
uv run main.py
uv run main.py --alias gemini-flash --loop basic
uv run main.py --alias openai-gpt-4o-mini --loop advanced
```

The default runs basic and advanced against both aliases and prints `PASS` or `FAIL` itself. Basic must contain `10065627`. Advanced must take at least two iterations and the sentence must contain `42000` and `50400`. Details: [level_4/README.md](level_4/README.md).

## What actually ran

A wired provider is not the same as a verified run.

- Level 4 passed all four combinations: `basic` and `advanced` on `openai-gpt-4o-mini` and `gemini-flash`.
- Level 3 with a key and `PASS`: OpenAI `gpt-4o-mini`, Anthropic, Gemini, Cursor. The local `.env` (not in git) currently has `claude-haiku-5-5`, `gemini-3.1-flash-lite`, and Cursor model `grok-4.7`.
- The assignment names `claude-sonnet-4-5` and `gemini-2.5-flash`. Those ids no longer work on new keys: Claude 4.5 is retired, and Gemini 2.5 is closed to new keys. The run used the replacements above. `.env.example` still has the assignment names.
- Level 3 wired only, with no key in this run: Grok, OpenRouter, Hugging Face, Cerebras, Unsloth. The assignment does not require all of them at once.
