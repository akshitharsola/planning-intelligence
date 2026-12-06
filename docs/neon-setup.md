# Connecting to the shared Neon database

The project's database now lives on Neon (project `planning-intelligence`,
branch `production`), not local Docker. This replaces the old
`docker-compose up` Postgres setup for day-to-day use — Docker Postgres still
works as an offline fallback (`docker-compose.yml` is unchanged), but the
shared Neon database is the default so the whole team sees the same data.

## Getting the connection string

The connection string is **not** in this repository and never will be — it
contains a live database password. Ask whoever set up the Neon project to
share it with you directly (a message, not a doc anyone else can read).

It looks like this:

```
postgresql://neondb_owner:<password>@<endpoint>.neon.tech/neondb?channel_binding=require&sslmode=require
```

## Setting it up locally

1. Copy `.env.example` to `.env` (if you haven't already):
   ```bash
   cp .env.example .env
   ```
2. Replace the `DATABASE_URL` line in your `.env` with the real connection
   string you were given.
3. `.env` is already gitignored — your copy stays local to your machine and
   is never committed.

That's it — no local Postgres, no Docker container needed. Run the app
normally (e.g. `uvicorn src.agent.demo_app:app --reload`) and it will read
and write against the shared Neon database.

## Notes

- Everyone sharing this connection string is reading/writing the **same**
  database. Be mindful before running ingestion jobs or anything destructive
  against it — coordinate with the team first.
- If you need an isolated database for local experiments (e.g. testing a new
  parser's ingestion without touching shared data), ask for a **Neon branch**
  instead of using the shared `production` branch directly — Neon branches
  are cheap, instant copies-on-write of the database.
- The local Docker Postgres setup (`docker-compose.yml`) still exists and
  works if you ever need to run fully offline; it is no longer the default
  and holds its own separate (stale) copy of the data.
