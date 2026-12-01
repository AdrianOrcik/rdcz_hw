# Level 2 — Scraper, n8n

No model, no database. The flow calls the Scrapling API on the host and prints one research card.

`index=0` is the latest card on `https://openai.com/research/index/`. A higher index is an older card. Change `index` on the HTTP Request node.

## Run

Start the API first. From `rdcz_hw/aiag_hw_2/scraper`:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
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

Open http://localhost:5678. Import [workflow.json](workflow.json) and execute the workflow. The Set node output has `index`, `category`, `date`, `header`, and `subheader`. With `index=0` those four text fields match the first card on the page and none of them is empty. Import the same file again to confirm it loads.
