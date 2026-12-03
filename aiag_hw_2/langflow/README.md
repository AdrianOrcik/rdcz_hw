# LangFlow

Own stack. It does not use the course container or the course volume.

## Run

Port 7860 may already be taken by the course container `my_langflow`. Stop it first. That keeps the course volume.

```bash
docker stop my_langflow
```

From `rdcz_hw/aiag_hw_2/langflow`:

```bash
docker compose up -d --build
```

The image adds `psycopg` on top of `langflowai/langflow`. Level 4 and level 5 read the database password from `../db/.env`.

Open http://localhost:7860. Level 1 is [level_1/flow.json](level_1/flow.json). How to run it: [level_1/README.md](level_1/README.md). Level 2 is [level_2/flow.json](level_2/flow.json). How to run it: [level_2/README.md](level_2/README.md). Level 3 is [level_3/flow.json](level_3/flow.json). How to run it: [level_3/README.md](level_3/README.md). Level 4 is [level_4/flow.json](level_4/flow.json). How to run it: [level_4/README.md](level_4/README.md). Level 5 is [level_5/flow.json](level_5/flow.json). How to run it: [level_5/README.md](level_5/README.md).
