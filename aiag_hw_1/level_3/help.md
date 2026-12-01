# Level 3 commands

Run these from `rdcz_hw/aiag_hw_1/level_3`.

## Setup

| Command | What it does |
| --- | --- |
| `cp .env.example .env` | Creates the local env file. Keys stay empty until you fill them in. `.env` is gitignored. |
| `uv sync` | Creates `.venv` and installs the provider SDKs from `pyproject.toml`. |

Fill only the keys you have. A model value is already set in `.env.example`. Grok accepts `GROK_API_KEY` or `XAI_API_KEY`. Unsloth also needs Unsloth Studio running at `UNSLOTH_BASE_URL` (`http://localhost:8888/v1`).

## Runner

| Command | What it does |
| --- | --- |
| `uv run main.py` | Runs the calculate scenario for every provider that has its env set. Same as `--check`. |
| `uv run main.py --check` | Same as the command above. Calls each configured provider and prints `PASS`, `FAIL`, or `SKIP`. |
| `uv run main.py --list` | Prints `configured` or `missing: ...` for every provider. Does not call any API. |
| `uv run main.py --only openai cursor` | Runs only the named providers. A named provider with a missing key is `FAIL`, not `SKIP`. |
| `uv run main.py --list --only grok` | Shows env status for the named providers only. Still does not call any API. |
| `uv run main.py --help` | Prints the argparse help for `--list`, `--check`, and `--only`. |

Provider names: `openai`, `anthropic`, `gemini`, `grok`, `openrouter`, `huggingface`, `cerebras`, `unsloth`, `cursor`.

An unknown name prints the valid list and exits with code `2`.

## One provider, no runner

Each script can be run on its own. It asks `What is 7821 multiplied by 1287?`, prints the tool call, then prints the model's sentence.

| Command | Provider |
| --- | --- |
| `uv run python -m providers.openai_provider` | OpenAI Chat Completions |
| `uv run python -m providers.anthropic_provider` | Anthropic Messages API |
| `uv run python -m providers.gemini_provider` | Google Gemini |
| `uv run python -m providers.grok_provider` | xAI Grok |
| `uv run python -m providers.openrouter_provider` | OpenRouter |
| `uv run python -m providers.huggingface_provider` | Hugging Face router |
| `uv run python -m providers.cerebras_provider` | Cerebras |
| `uv run python -m providers.unsloth_provider` | Unsloth Studio on localhost |
| `uv run python -m providers.cursor_provider` | Cursor local agent |

## How to read the result

`PASS` means `calculate` returned `10065627` and that number is in the final sentence.

`SKIP` means `--check` left out a provider because its key or model is missing.

`FAIL` means the call errored, the tool result was wrong, the answer did not contain `10065627`, or you named that provider with `--only` and its env is missing.

Exit code `0` means nothing failed. Skipped providers do not fail the run. Exit code `1` means at least one selected provider failed.
