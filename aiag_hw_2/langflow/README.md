# LangFlow

Own stack. It does not use the course container or the course volume.

## Run

Port 7860 may already be taken by the course container `my_langflow`. Stop it first. That keeps the course volume.

```bash
docker stop my_langflow
```

From `rdcz_hw/aiag_hw_2/langflow`:

```bash
docker compose up -d
```

Open http://localhost:7860. The level 1 flow is not in this folder yet.
