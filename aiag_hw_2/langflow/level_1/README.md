# Level 1 — Hello world, LangFlow

No scraper, no model, no database. The flow is Chat Input, then a component that ignores the trigger and returns `hello from langflow`, then Chat Output.

## Run

Port 7860 may already be taken by the course container `my_langflow`. Stop it first. That keeps the course volume.

```bash
docker stop my_langflow
```

From `rdcz_hw/aiag_hw_2/langflow`:

```bash
docker compose up -d
```

Open http://localhost:7860. Import [flow.json](flow.json). In the Playground, send any message. The reply is `hello from langflow`. Import the same file again to confirm it loads.
