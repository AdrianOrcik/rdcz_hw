# Level 2 — Scraper, LangFlow

No model, no database. The flow calls the Scrapling API on the host and prints one research card.

`index=0` is the latest card on `https://openai.com/research/index/`. A higher index is an older card. Change `index` in the Scrape card component.

## Run

Start the API first. From `rdcz_hw/aiag_hw_2/scraper`:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Port 7860 may already be taken by the course container `my_langflow`. Stop it first. That keeps the course volume.

```bash
docker stop my_langflow
```

From `rdcz_hw/aiag_hw_2/langflow`:

```bash
docker compose up -d
```

Open http://localhost:7860. Import [flow.json](flow.json). In the Playground, send any message. The reply has `index`, `category`, `date`, `header`, and `subheader`. With `index=0` those four text fields match the first card on the page and none of them is empty. Import the same file again to confirm it loads.
