# Level 5 — Agent, LangFlow

A chat agent on top of level 4. The input is a question. The tools are `search_articles`, `get_article`, and `scrape_now`.

1. `search_articles` matches each word in the query against `title` or `tldr`. It returns `url`, `title`, `tldr`, and `scraped_at`. It does not return the article text.
2. `get_article` reads one row by exact `url`. It returns the same four fields. It does not return the article text.
3. `scrape_now` runs the level 4 steps for `index=0`. A stored row returns the stored `tldr` and does not call `/article` or the model. A missing row fetches the article, summarizes it, and inserts `url`, `title`, `text`, and `tldr`. The tool returns the summary, not the article text.
4. `Agent` calls `search_articles` first. It calls `get_article` when a row matches and answers from that `tldr`. It calls `scrape_now` only when both reads return no row. `Allow model knowledge` is off: if the tldr does not answer, the agent says it does not know. Turn it on and the agent may add what the model knows, and it says that part is not from the database.

The proxy key and the model alias stay in `rdcz_hw/aiag_hw_2/scraper/.env`. This JSON only names `LITELLM_API_KEY` and `LITELLM_MODEL`. The database password is not in this file. The container reads `POSTGRES_USER`, `POSTGRES_PASSWORD`, and `POSTGRES_DB` from `db/.env`. The host is `host.docker.internal` and the port is `5433`.

## Run

Postgres, the scraper, the LiteLLM proxy, and LangFlow must already be running. See [level 4](../level_4/README.md) for those four processes.

Level 4 may already have left a row in `articles`. Clear it before the empty-table check:

```bash
docker exec aiag-hw2-postgres psql -U aiag -d aiag_hw_2 -c "DELETE FROM articles"
```

Open http://localhost:7860. Import [flow.json](flow.json).

## Check

Open the Playground on this flow.

Ask `What is the latest research card about?` The Agent log shows `search_articles` and then `scrape_now`. The answer uses the returned `tldr`. One row is in the table:

```bash
docker exec aiag-hw2-postgres psql -U aiag -d aiag_hw_2 -c "SELECT url, title, scraped_at FROM articles"
```

Ask the same question again. The log shows `search_articles` or `get_article`. `scrape_now` does not run. The answer uses the stored `tldr`. The table still has one row.

`scrape_now` still calls `/scrape` on a fresh store, because the article URL comes from the index. `/article` and the model run only on that first store.

Import the same file again to confirm it loads.
