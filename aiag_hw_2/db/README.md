# Homework Postgres

Postgres for level 4 and later. It is not the course stack in `aiag-rdcz-5/03_N8N/databases`. The only table is `articles`.

From `rdcz_hw/aiag_hw_2/db`, copy the example env and set a password. `.env` stays out of git.

```bash
cp .env.example .env
docker compose up -d
```

Host port `5433` maps to `5432` in the container. n8n and LangFlow reach it at `host.docker.internal:5433`. The database name and user come from `.env` (`aiag_hw_2` and `aiag` in the example).

Port `5433` must be free. If the course container `n8n-db-postgres` is running, stop it first. This stack does not use that data.

The init script runs only on an empty volume. `docker compose down -v` deletes the rows. The next `up` creates `articles` again.
