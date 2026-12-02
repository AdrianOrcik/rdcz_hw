# Level 4 — Database, n8n

A copy of level 3, plus Postgres. The five level 3 nodes stay in order. `FetchArticle` reads the URL from `SelectCard`, because the node before it is now the lookup.

1. `Create table` creates `articles` if it is missing (`url`, `title`, `text`, `tldr`, `scraped_at`).
2. `SelectCard` calls `/scrape` and returns the card plus `article_url`.
3. `LookupArticle` reads that URL from `articles`. It always outputs one item, including when the table has no row.
4. `Row exists` checks `tldr`.
5. A stored row goes to `Set cached`. That prints the card fields and the stored `tldr`. It does not call `/article` or the model.
6. A missing row follows level 3: `FetchArticle`, `BuildPrompt`, `ConvertToLLM`, `Set fields`.
7. `InsertArticle` writes `article_url`, `header`, the article text, and `tldr`. `scraped_at` is the column default.

The first run's summary is on `Set fields`. `InsertArticle` only writes the row. The second run ends on `Set cached`.

The proxy key and the model alias stay in `rdcz_hw/aiag_hw_2/scraper/.env`. This JSON only names `$env.LITELLM_API_KEY` and `$env.LITELLM_MODEL`. The database password is not in this file. Create a credential named `Postgres account` in this n8n (host `host.docker.internal`, port `5433`, database `aiag_hw_2`, user `aiag`, SSL off), then select it on `Create table`, `LookupArticle`, and `InsertArticle`. The password is the one in `db/.env`.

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

Port 5678 may already be taken by the course container `n8n-custom`. Stop it first. That keeps the course volume.

```bash
docker stop n8n-custom
```

From `rdcz_hw/aiag_hw_2/n8n`:

```bash
docker compose up -d
```

Open http://localhost:5678. Import [workflow.json](workflow.json). Bind `Postgres account` on the three Postgres nodes. Execute the workflow.

The first run reaches `FetchArticle` and `ConvertToLLM`. `Set fields` has a short `tldr`. One row is in `articles`:

```bash
docker exec aiag-hw2-postgres psql -U aiag -d aiag_hw_2 -c "SELECT url, title, scraped_at FROM articles"
```

Execute the same workflow again. The run stops at `Set cached` with the same `tldr`. `FetchArticle` and `ConvertToLLM` do not run. The table still has one row. `SelectCard` still runs, because the article URL comes from the index. Import the same file again to confirm it loads.
