# Level 4 — Database, LangFlow

A copy of level 3, plus Postgres. The five level 3 components stay. `Insert article` sits before `Set fields`, because `Set fields` drops the article text and the insert still needs it.

1. `Create table` creates `articles` if it is missing (`url`, `title`, `text`, `tldr`, `scraped_at`).
2. `Select card` calls `/scrape` and returns the card plus `article_url`. `index` is a field on this component. `0` is the latest card.
3. `Lookup article` reads that URL from `articles`. A missing row has an empty `tldr`.
4. `Row exists` checks `tldr`.
5. A stored row goes to `Set cached` and its own Chat Output. That prints the card fields and the stored `tldr`. It does not call `/article` or the model.
6. A missing row follows level 3: `Fetch article`, `Build prompt`, `Convert to LLM`, then `Insert article`, then `Set fields`, then the other Chat Output.
7. `Insert article` writes `article_url`, `header`, the article text, and `tldr`. `scraped_at` is the column default.

The first run's summary is on `Set fields`. The second run ends on `Set cached`.

The proxy key and the model alias stay in `rdcz_hw/aiag_hw_2/scraper/.env`. This JSON only names `LITELLM_API_KEY` and `LITELLM_MODEL`. The database password is not in this file. The container reads `POSTGRES_USER`, `POSTGRES_PASSWORD`, and `POSTGRES_DB` from `db/.env`. The host is `host.docker.internal` and the port is `5433`.

## Run

Start Postgres from `rdcz_hw/aiag_hw_2/db`. Copy `.env.example` to `.env` and set `POSTGRES_PASSWORD` first. This is not the course database. Port `5433` must be free.

```bash
cd rdcz_hw/aiag_hw_2/db
cp .env.example .env
docker compose up -d
```

Start the proxy in `~/Documents/GitHub/ai-proxy`. It listens on `127.0.0.1:4000`.

From `rdcz_hw/aiag_hw_2/scraper`:

```bash
python main.py
```

Port 7860 may already be taken by the course container `my_langflow`. Stop it first. That keeps the course volume.

```bash
docker stop my_langflow
```

From `rdcz_hw/aiag_hw_2/langflow`:

```bash
docker compose up -d --build
```

Open http://localhost:7860. Import [flow.json](flow.json). In the Playground, send any message.

The first run reaches `Fetch article` and `Convert to LLM`. `Set fields` has a short `tldr`. One row is in `articles`:

```bash
docker exec aiag-hw2-postgres psql -U aiag -d aiag_hw_2 -c "SELECT url, title, scraped_at FROM articles"
```

Send a message again. The run stops at `Set cached` with the same `tldr`. `Fetch article` and `Convert to LLM` do not run. The table still has one row. `Select card` still runs, because the article URL comes from the index. Change `index` on `Select card` for an older card. Import the same file again to confirm it loads.
