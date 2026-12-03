# Level 3 — TLDR, LangFlow

Five steps. Each component does one thing.

1. `Select card` calls `/scrape` and returns the card plus `article_url`. `index` is a field on this component. `0` is the latest card.
2. `Fetch article` calls `/article` with that URL and returns the text.
3. `Build prompt` writes the TLDR instruction. Replace this component to ask for something else.
4. `Convert to LLM` posts the prompt to the LiteLLM proxy. The key and the model come from the environment.
5. `Set fields` prints `index`, `category`, `date`, `header`, `subheader`, and `tldr`. It does not print the article.

The proxy key and the model alias stay in `rdcz_hw/aiag_hw_2/scraper/.env`. This JSON only names `LITELLM_API_KEY` and `LITELLM_MODEL`. The call uses `http://host.docker.internal:4000`.

## Run

Start the proxy in `~/Documents/GitHub/ai-proxy` first. It listens on `127.0.0.1:4000`.

From `rdcz_hw/aiag_hw_2/scraper`:

```bash
python main.py
```

Port 7860 may already be taken by the course container `my_langflow`. Stop it first. That keeps the course volume.

```bash
docker stop my_langflow
```

From `rdcz_hw/aiag_hw_2/langflow`, recreate the container so it reads `scraper/.env`:

```bash
docker compose up -d
```

Open http://localhost:7860. Import [flow.json](flow.json). In the Playground, send any message. `Build prompt` contains the article. `Convert to LLM` returns the model reply. `Set fields` has the card header and a short `tldr`. Change `index` on `Select card` for an older card. Import the same file again to confirm it loads.
