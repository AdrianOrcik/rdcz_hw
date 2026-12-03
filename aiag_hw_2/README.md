# AIAG homework 2

An agent in n8n and in LangFlow. It scrapes a public page through a local HTTP API, summarizes with an LLM, stores the result, and later answers from that store. The assignment is in [assignment.md](assignment.md). Five levels, in order. Each level is two JSON files: one n8n workflow and one LangFlow flow. Keys stay in the environment. They do not go in JSON, code, or git.

n8n runs from [n8n/](n8n) at `http://localhost:5678`. LangFlow runs from [langflow/](langflow) at `http://localhost:7860`. Scraping is the Python service in [scraper/](scraper). Both platforms call it at `http://host.docker.internal:8000`. Scrapling is not installed in either image. Postgres for level 4 runs from [db/](db) and publishes `5433`.

Homework 2 is complete. n8n and LangFlow each have levels 1–5, plus the n8n, LangFlow, and Postgres compose files. The level READMEs state the check.

## Scraper

[scraper/main.py](scraper/main.py) is Python 3.12. [Scrapling](https://github.com/D4Vinci/Scrapling) fetches `https://openai.com/research/index/` and one article. It listens on `0.0.0.0:8000`. It does not call a model.

`GET /scrape` takes that index URL and `index`. `index=0` is the latest card. The JSON has `url`, `index`, `category`, `date`, `header`, `subheader`, and `article_url`. `GET /article` takes that article URL and returns `article_url` and `text`. The article URL must start with `https://openai.com/index/`.

Details and the error codes: [scraper/README.md](scraper/README.md).

## Level 1 — Hello world

No scraper, no model, no database. A trigger goes in. A fixed sentence comes out.

n8n: [n8n/level_1/workflow.json](n8n/level_1/workflow.json). Manual Trigger, then a Set node whose `message` is `hello from n8n`. How to run it: [n8n/level_1/README.md](n8n/level_1/README.md).

LangFlow: [langflow/level_1/flow.json](langflow/level_1/flow.json). Chat Input, then a component whose message is `hello from langflow`, then Chat Output. How to run it: [langflow/level_1/README.md](langflow/level_1/README.md).

## Level 2 — Scraper

Builds on level 1. No model, no database.

n8n: [n8n/level_2/workflow.json](n8n/level_2/workflow.json) calls `/scrape` and prints `index`, `category`, `date`, `header`, and `subheader`. How to run it: [n8n/level_2/README.md](n8n/level_2/README.md).

The assignment asks for a page title and a piece of page text from one endpoint. This flow prints a research card. The article body is the separate `/article` call, used from level 3.

LangFlow: [langflow/level_2/flow.json](langflow/level_2/flow.json). Chat Input, then a component that calls `/scrape` and prints the same five fields, then Chat Output. How to run it: [langflow/level_2/README.md](langflow/level_2/README.md).

## Level 3 — TLDR

Builds on level 2. Same scrape, then one LLM call. The output is a short summary, not the article.

n8n: [n8n/level_3/workflow.json](n8n/level_3/workflow.json). Five nodes: `SelectCard` (`/scrape`), `FetchArticle` (`/article`), `BuildPrompt`, `ConvertToLLM`, `Set fields`. The last node prints the card fields and `tldr`. It does not print the article. How to run it: [n8n/level_3/README.md](n8n/level_3/README.md).

The assignment names `OPENAI_API_KEY`. This workflow calls the local LiteLLM proxy at `127.0.0.1:4000` with `$env.LITELLM_API_KEY` and `$env.LITELLM_MODEL`. Those values live in `scraper/.env`, which is not in git. The JSON names the variables only. The proxy itself is outside this repo (lesson `11_litellm`, started from `~/Documents/GitHub/ai-proxy`).

LangFlow: [langflow/level_3/flow.json](langflow/level_3/flow.json). Five components: `Select card` (`/scrape`), `Fetch article` (`/article`), `Build prompt`, `Convert to LLM`, `Set fields`. The last component prints the card fields and `tldr`. It does not print the article. `index` is a field on `Select card`. The JSON names `LITELLM_API_KEY` and `LITELLM_MODEL`. The container reads them from `scraper/.env`. How to run it: [langflow/level_3/README.md](langflow/level_3/README.md).

## Level 4 — Database

Builds on level 3. The level 3 nodes stay. Postgres is added around them.

The database is [db/](db), not the course stack. From a container the host is `host.docker.internal` and the port is `5433`. The example database is `aiag_hw_2` and the example user is `aiag`. The password stays in `db/.env`.

n8n: [n8n/level_4/workflow.json](n8n/level_4/workflow.json). `Create table` makes `articles`. `LookupArticle` reads the card's `article_url`. A stored row ends at `Set cached` and does not call `/article` or the model. A missing row follows level 3 and `InsertArticle` writes `url`, `title`, `text`, and `tldr`. How to run it: [n8n/level_4/README.md](n8n/level_4/README.md).

LangFlow: [langflow/level_4/flow.json](langflow/level_4/flow.json). The level 3 components stay. `Lookup article` reads `article_url`. A stored row ends at `Set cached` and does not call `/article` or the model. A missing row follows level 3 and `Insert article` writes `url`, `title`, `text`, and `tldr` before `Set fields`. The container reads the database password from `db/.env`. How to run it: [langflow/level_4/README.md](langflow/level_4/README.md).

## Level 5 — Agent

Builds on level 4. A chat agent answers from a stored TLDR. `scrape_now` runs the level 4 steps and calls `/article` and the model only when that URL is not in `articles`.

n8n: [n8n/level_5/workflow.json](n8n/level_5/workflow.json). The input is a chat question. The tools are `search_articles`, `get_article`, and `scrape_now`. The level 4 nodes stay and are the `scrape_now` tool. How to run it: [n8n/level_5/README.md](n8n/level_5/README.md).

LangFlow: [langflow/level_5/flow.json](langflow/level_5/flow.json). The input is a chat question. The tools are `search_articles`, `get_article`, and `scrape_now`. `scrape_now` is one component that runs the level 4 steps. How to run it: [langflow/level_5/README.md](langflow/level_5/README.md).
