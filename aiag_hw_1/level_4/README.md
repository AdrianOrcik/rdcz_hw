# Level 4 — LiteLLM gateway

The script speaks the OpenAI format to one local proxy. The alias in `model` picks the provider. Provider keys stay on the proxy.

Start the proxy in `~/Documents/GitHub/ai-proxy` first. Copy `.env.example` to `.env` and set `LITELLM_API_KEY` to that proxy's `LITELLM_MASTER_KEY`, or to a virtual key from `http://localhost:4000/ui`.

## Run

```bash
uv sync
uv run main.py
```

Default runs the level 1 loop and the level 2 loop against `openai-gpt-4o-mini` and `gemini-flash`.

```bash
uv run main.py --alias gemini-flash --loop basic
uv run main.py --alias openai-gpt-4o-mini --loop advanced
```
