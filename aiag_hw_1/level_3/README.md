# Level 3 — one provider at a time

The same basic calculate loop as Level 1, once per provider. Each provider lives in its own script under `providers/`.

## Setup

```bash
cp .env.example .env
```

Fill in the keys you have. Empty keys are skipped by `--check`. Unsloth also needs Unsloth Studio running at `UNSLOTH_BASE_URL`.

```bash
uv sync
```

## Run

```bash
uv run main.py --list
uv run main.py --check
uv run main.py --only anthropic gemini
uv run python -m providers.anthropic_provider
```

`--list` only reads the environment. `--check` runs the question against every configured provider. A provider named with `--only` fails when its key is missing. Exit code is 1 when a selected provider fails.
