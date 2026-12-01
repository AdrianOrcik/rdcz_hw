# Level 3 — TLDR, n8n

Five steps. Each node does one thing.

1. `SelectCard` calls `/scrape` and returns the card plus `article_url`.
2. `FetchArticle` calls `/article` with that URL and returns the text.
3. `BuildPrompt` writes the TLDR instruction. Replace this node to ask for something else.
4. `ConvertToLLM` posts `$json.prompt` to the LiteLLM proxy. It does not know about the article.
5. `Set fields` prints `index`, `category`, `date`, `header`, `subheader`, and `tldr`. It does not print the article.

The proxy key and the model alias stay in `rdcz_hw/aiag_hw_2/scraper/.env`. This JSON only names `$env.LITELLM_API_KEY` and `$env.LITELLM_MODEL`.

## Run

Start the proxy in `~/Documents/GitHub/ai-proxy` first. It listens on `127.0.0.1:4000`.

From `rdcz_hw/aiag_hw_2/scraper`, restart the API so it serves `/article`. The old process still has `/tldr`.

```bash
python main.py
```

Port 5678 may already be taken by the course container `n8n-custom`. Stop it first. That keeps the course volume.

```bash
docker stop n8n-custom
```

From `rdcz_hw/aiag_hw_2/n8n`, recreate the container so it reads `.env` and allows `$env` in nodes:

```bash
docker compose up -d
```

Open http://localhost:5678. Import [workflow.json](workflow.json) and execute the workflow. `BuildPrompt` contains the article. `ConvertToLLM` returns `choices`. `Set fields` has the card header and a short `tldr`. Change `index` on `SelectCard` for an older card. Import the same file again to confirm it loads.
