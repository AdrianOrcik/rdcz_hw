# Assignment

Build an agent in n8n and in LangFlow. The agent works with a database, uses tools, and answers a question through an LLM.

Do the levels in order. Start the next level only after the previous one. Submit your own workflows, not a finished flow from the course.

The deliverable of a level is two JSON files: one n8n workflow and one LangFlow flow. Never put a key in a JSON file, in code, or in git. Read it from the environment.

Run n8n from `rdcz_hw/aiag_hw_2/n8n` at `http://localhost:5678`. Run LangFlow from `rdcz_hw/aiag_hw_2/langflow` at `http://localhost:7860`. Do both platforms at every level.

From Level 2, scraping is a small local HTTP API that uses Scrapling. Do not install Scrapling in the n8n image or the LangFlow image. Both platforms call that API.

## Level 1 — Hello world

Required. No scraper, no model, no database.

- Start both compose stacks.
- One flow in each platform. A trigger goes in. A fixed sentence comes out: `hello from n8n` or `hello from langflow`.

Done when both UIs return that sentence and both JSON files import again.

## Level 2 — Scraper

Builds on Level 1. No model and no database.

- A Python 3.12 service uses Scrapling. It has one endpoint and accepts one URL from a fixed list of static public pages.
- The n8n flow and the LangFlow flow call it at `host.docker.internal`.
- Each flow prints the page title and a piece of the page text.

Done when both flows print the title and a piece of text from the same page.

## Level 3 — TLDR

Builds on Level 2. Same scrape, then one LLM call.

- The key is `OPENAI_API_KEY`. The model name comes from the environment too.
- The model writes a short summary of the scraped text.

Done when the output is a short summary and not the whole page.

## Level 4 — Database

Builds on Level 3. Use the Postgres stack in `aiag-rdcz-5/03_N8N/databases`. From a container the host is `host.docker.internal` and the port is `5433`.

- Store each page in a table `articles` with `url`, `title`, `text`, `tldr`, and `scraped_at`.
- The first run scrapes, summarizes, and inserts the row.
- The second run reads that URL and does not scrape again.

Done when the second run returns the stored TLDR.

## Level 5 — Agent

Builds on Level 4. This level is the course submission.

- The input is a chat question.
- The agent has three tools: `search_articles`, `get_article`, and `scrape_now`.
- The model answers from a stored TLDR. It calls `scrape_now` only when that page is not in the table.

Done when the log shows a tool call and the answer uses the stored content.
