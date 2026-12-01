# Level 1 — Hello world, n8n

No scraper, no model, no database. The flow is Manual Trigger, then a Set node whose `message` field is `hello from n8n`.

## Run

Port 5678 may already be taken by the course container `n8n-custom`. Stop it first. That keeps the course volume.

```bash
docker stop n8n-custom
```

From `rdcz_hw/aiag_hw_2/n8n`:

```bash
docker compose up -d
```

Open http://localhost:5678. This volume has no owner yet, so create one in the browser. The course login belongs to the course volume, not this one.

Import [workflow.json](workflow.json) and execute the workflow. The Set node output is `hello from n8n`. Import the same file again to confirm it loads.
