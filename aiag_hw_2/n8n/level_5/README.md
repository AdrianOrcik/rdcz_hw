# Level 5 — Agent, n8n

A copy of level 4, plus a chat agent. The level 4 nodes stay in order and are the `scrape_now` tool. The manual trigger is now `When Executed by Another Workflow`. `Return tldr` sits after `InsertArticle`, so a fresh scrape returns the summary instead of the insert result. A stored row still ends on `Set cached`.

The chat is a separate entry:

1. `When chat message received` sends the question to `Model knowledge`, then to `AI Agent`. `allowModelKnowledge` is `false`: if the tldr does not answer, the agent says it does not know. Set it to `true` and the agent may add what the model knows, and it says that part is not from the database.
2. `LiteLLM` is the chat model. It calls the same proxy as level 4.
3. `search_articles` looks up `title` and `tldr`. It does not return the article text.
4. `get_article` reads one row by `url`. It does not return the article text.
5. `scrape_now` runs this same workflow from `When Executed by Another Workflow`. That runs the level 4 branch for `index=0`.

The agent calls `search_articles` first, then `get_article` when a row matches, and answers from that `tldr`. It calls `scrape_now` only when both reads return no row.

This JSON names `$env.LITELLM_MODEL` and the credentials `Postgres account` and `LiteLLM account`. It does not contain the database password or the proxy key.

## Run

Postgres, the scraper, the LiteLLM proxy, and n8n must already be running. See [level 4](../level_4/README.md) for those four processes.

Open http://localhost:5678. Import [workflow.json](workflow.json).

On `Create table`, `LookupArticle`, `InsertArticle`, `search_articles`, and `get_article`, select `Postgres account`.

Create an OpenAI credential named `LiteLLM account`. Base URL `http://host.docker.internal:4000/v1`. The API key is `LITELLM_API_KEY` from `rdcz_hw/aiag_hw_2/scraper/.env`. Select that credential on `LiteLLM`.

Open `scrape_now` and choose this workflow, `level_5_agent`. The file has no workflow id, so the choice is made after import. Save the workflow.

## Check

Open the chat on this workflow.

If `articles` is empty, ask `What is the latest research card about?` The log shows `search_articles` and then `scrape_now`. The answer uses the returned `tldr`. One row is in the table:

```bash
docker exec aiag-hw2-postgres psql -U aiag -d aiag_hw_2 -c "SELECT url, title, scraped_at FROM articles"
```

Ask again about that same title. The log shows `search_articles` or `get_article`. `scrape_now` does not run. The answer uses the stored `tldr`. The table still has one row.

`SelectCard` still runs inside `scrape_now`, because the article URL comes from the index. `FetchArticle` and `ConvertToLLM` run only on the first store.

Import the same file again to confirm it loads.
