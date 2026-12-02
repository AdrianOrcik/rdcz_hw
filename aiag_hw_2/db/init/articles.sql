CREATE TABLE IF NOT EXISTS articles (
    url        TEXT PRIMARY KEY,
    title      TEXT NOT NULL,
    text       TEXT NOT NULL,
    tldr       TEXT NOT NULL,
    scraped_at TIMESTAMP NOT NULL DEFAULT now()
);
