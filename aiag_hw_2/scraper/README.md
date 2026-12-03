# Scraper

Python 3.12 HTTP API. [Scrapling](https://github.com/D4Vinci/Scrapling) fetches `https://openai.com/research/index/` and one article. `requirements.txt` installs the `fetchers` extra, which is what provides `Fetcher`.

`index=0` is the latest card. `index=1` is the one before it.

`/scrape` returns the card and `article_url`. `/article` takes that URL and returns the article text. This process does not call a model.

## Run

From `rdcz_hw/aiag_hw_2/scraper`:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

The process listens on `0.0.0.0:8000`. n8n and LangFlow reach it at `http://host.docker.internal:8000`.

```bash
curl -s "http://127.0.0.1:8000/scrape?url=https://openai.com/research/index/&index=0"
```

`/scrape` JSON has `url`, `index`, `category`, `date`, `header`, `subheader`, and `article_url`. It has no `text`. `/article?url=` returns `article_url` and `text`. The URL must start with `https://openai.com/index/`. Any other URL is 400. A missing or non-integer `index` is 400. An index outside the card list is 404 and the body includes `count`. A failed fetch is 502.
