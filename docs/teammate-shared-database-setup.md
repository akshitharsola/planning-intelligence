# Pointing your local setup at the shared (Neon) database

Goal: query the real, shared planning data — instead of your own empty local Postgres — without
running any ingestion yourself. The shared database is a **read-only snapshot**: ingestion only
ever runs on the owner's machine (see `docs/superpowers/plans/2026-12-03-shared-database-hosting.md`
for why), and the owner pushes a refreshed copy up after each local ingestion run. You read it;
you don't write to it.

## 1. Get the connection string

Ask the owner for the Neon connection string directly (Slack/in person/etc.) — it's a real
credential and isn't in the repo or any public place. It looks like:

```
postgresql://neondb_owner:<password>@ep-little-fog-bjcb38yc-pooler.c-3.eu-west-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require
```

Treat it like a password: don't commit it, don't paste it into a chat log that gets shared
publicly, don't put it in a script argument that ends up in shell history on a shared machine.

## 2. Set up the repo (same as the normal setup, with one difference)

Follow the README's "Setup" section as usual (clone, create your venv/conda env,
`pip install -e ".[dev]"`, `git config core.hooksPath .githooks`) — **except**:

- Skip `docker compose up -d`. You don't need a local Postgres at all.
- Skip `alembic upgrade head`. The schema already exists on the shared database; running
  migrations against it isn't your job (and isn't needed — the owner already did this).

Instead of `cp .env.example .env`, create `.env` with:

```bash
DATABASE_URL=postgresql://neondb_owner:<password>@ep-little-fog-bjcb38yc-pooler.c-3.eu-west-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require
DATA_DIR=./data
LOG_LEVEL=INFO
```

Every script and app in this repo reads one `DATABASE_URL` (`src/core/db/session.py`) — there's no
separate "shared mode" flag or code path. Pointing `DATABASE_URL` at Neon instead of
`localhost:5432` is the entire change.

(Leave out `OLLAMA_BASE_URL`/`OLLAMA_MODEL` unless you're also running the optional local chat/demo
LLM step — see `docs/agent-demo.md` and `.env.example` for that, it's unrelated to the database.)

## 3. Run things directly — skip `start_stack.sh`

`scripts/start_stack.sh` always brings up the local Docker Postgres container, which you don't
have and don't need here. Instead, run what you actually want directly, e.g.:

```bash
python scripts/run_agent_demo.py
```

then open `http://localhost:8020`. It connects using your `.env`'s `DATABASE_URL`, so it reads the
shared Neon data.

## 4. What "stale until the next push" means

The shared database only has what was true as of the owner's last
`python scripts/push_snapshot.py` run on their machine. There's no cron job keeping it current —
that's the point (ingestion cost stays off the cloud entirely). If you ask the owner, they can
tell you when they last pushed, or just re-push before something you need to see fresh data for
(a demo, a specific application decided recently).

Practically:
- You will never see partial/in-progress ingestion — a push is always a consistent full replace.
- You might be looking at data that's a few days old relative to the owner's local database.
- If a number looks off compared to what the owner sees locally, that's the most likely reason —
  ask them to re-push before assuming something is broken.

## What you can't do

- You can't write to the shared database (no ingestion access, no reason to). If you need to run
  ingestion yourself, do it against your own local Postgres (the normal `docker compose up -d`
  setup) — not against Neon.
- There's no per-teammate account or access control on the connection string — the underlying data
  is public record and the repo itself is public, so a shared read-only connection string is being
  treated as good enough for now. Don't rely on this for anything that would need real
  authentication.
