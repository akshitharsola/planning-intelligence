# Shared database hosting (teammate access / going live)

**Goal:** Right now the entire project (web app, agent demo, ingestion scripts) only ever talks to
a Postgres+PostGIS container running locally via `docker compose`, on one machine. A teammate
cannot query it; nothing deployed can reach it; if this machine is off, there is no data. Scope
how to give the data a real, shared home — without taking on ongoing hosting cost for the scraping
itself.

**Status:** Implemented 2026-12-03. Neon project created (`planning-intelligence`, AWS eu-west-2
London, free tier), schema migrated via `alembic upgrade head` against it, PostGIS enabled, and
`scripts/push_snapshot.py` written and run successfully — full parity confirmed against local
(`dhlgh_applications` 22,971, `decision_documents` 5,017, `decision_items` 30,878 rows, each
matching local exactly). The demo agent was run directly against the Neon connection string and
returned correct answers, proving the hosted copy is independently queryable.

Two real bugs surfaced and fixed while building the push script, both worth knowing about for
anyone writing a similar cross-database ORM copy:
1. `session.expunge(row)` alone does **not** make a fetched-from-elsewhere ORM object insertable
   on a different session — it still carries its primary key, so SQLAlchemy treats it as a
   "persistent, unchanged" object and `bulk_save_objects` silently no-ops it (no error, no
   warning, just a commit with no INSERT issued). `sqlalchemy.orm.make_transient()` after
   `expunge()` is required to reset that state.
2. A `GENERATED ALWAYS AS (...)` column (`decision_items.search_vector`, a computed `tsvector`)
   cannot be given an explicit value on INSERT at all — Postgres rejects it outright. The fetched
   ORM row still carries whatever value it had on the source side, so that attribute must be
   explicitly cleared (set to `None`) before re-inserting, letting the destination compute its
   own value the same way the source did.

The Neon CLI, Claude Code skills, and MCP server were also installed and authenticated this
session (`neon --version` 9.12.4, signed in, `neon-postgres` plugin installed at user scope — see
https://neon.com/prompts/agent-setup.md for the setup flow used).

## The owner's explicit design choice (2026-12-03)

Ingestion (the DHLGH pull, County/City document scraping) keeps running **locally, on this Mac**,
on whatever cadence it already runs today (manual, or `scripts/run_weekly_ingestion.sh` if/when
that's scheduled here). The cloud-hosted database is a **read-only snapshot of the latest local
state** — refreshed by pushing an updated dump up after each local ingestion run, not by running
any scraping or cron job on the cloud side. This keeps cloud cost to "store ~200MB and serve reads"
only, never "run scrapers against council websites on a schedule, in production, with its own
secrets and failure modes."

Practical effect: no provider's own cron/scheduler feature is needed for this project. That
removes an entire axis of the hosting decision — only "does it support PostGIS, and is it cheap at
this size" matters, not "can it run my Python scripts."

## Current state (confirmed 2026-12-03)

- Database size: **158 MB** total (`dhlgh_applications` 60MB, `decision_items` 50MB,
  `decision_documents` 28MB, plus PostGIS system tables). Small; fits comfortably in any free tier
  checked below.
- Requires the **PostGIS extension** (`site_geometry` columns in `application.py` and
  `dhlgh_application.py`) — not every "just Postgres" host supports this out of the box.
- `.env`'s `DATABASE_URL` is the only thing every script/app reads to find the database
  (`src/core/db/session.py`) — switching targets is a one-line config change, not a code change.
- Repo is public on GitHub (`akshitharsola/planning-intelligence`) — the data itself (council
  planning applications) is public record, so there's no confidentiality requirement driving the
  hosting choice; cost and simplicity should.

## Hosting options for the shared/live database (checked 2026-12-03)

| Provider | PostGIS | Cheapest tier that fits 158MB | Notes |
|---|---|---|---|
| **Neon** | Yes, all plans | Free — 1GB storage, 100 compute-hours/mo, scales to zero (no pause) | Serverless Postgres; branching could be handy later (a dev-only branch), not needed now |
| **Supabase** | Yes | Free — 500MB, but **pauses after 7 days of inactivity** | Pause is a real risk here: the whole point is a steady read-only endpoint; a paused DB means the live app goes down until someone manually resumes it |
| **Render** | Yes (Postgres 13+) | Free Postgres exists (256MB RAM) but expiry terms weren't independently confirmed; cheapest paid is $6/mo | Needs a second look at the free tier's actual expiry policy before relying on it |
| **Railway** | No PostGIS on the default template — needs their separate PostGIS marketplace template | No free tier for managed databases; cheapest is Hobby, $5/mo | Extra step (deploy the PostGIS template, not the default Postgres one) |
| **AWS RDS** | Yes | 12-month new-account free tier (750 instance-hours, 20GB), then pay-per-hour | Most "enterprise," most setup (VPC/security groups), no permanent free tier — overkill for this project's current size |

**Recommendation: Neon.** Free tier fits with headroom (1GB vs. 158MB), supports PostGIS natively,
and — critically given the "push a refreshed snapshot periodically" model — does **not** pause or
delete an inactive project, unlike Supabase's free tier. Supabase would otherwise be a close
second (also free, also native PostGIS) if its 7-day pause risk is acceptable, e.g. if the refresh
cadence is reliably more often than weekly.

## How the "push a snapshot" refresh actually works

- [x] Refresh mechanism: no `pg_dump`/`pg_restore` available on this machine, so
      `scripts/push_snapshot.py` does the equivalent in pure Python/SQLAlchemy instead — read
      every row from the local engine via the existing ORM models, write them to the cloud engine.
      Works identically for this project's purposes; see the two bugs noted above if reusing this
      pattern elsewhere.
- [x] Refresh granularity: **full replace**, as recommended. Each run truncates all three synced
      tables on the cloud side (`RESTART IDENTITY CASCADE`, children before parents) and
      re-inserts everything from local. Confirmed fast enough in practice: the full ~59,000-row
      push (22,971 + 5,017 + 30,878) completes in well under a minute.
- [x] `scripts/push_snapshot.py` written (Python, not a shell script as originally sketched —
      `pg_dump`/`psql` aren't installed on this machine, and the ORM-based approach needed no new
      dependency). Reads `CLOUD_DATABASE_URL` from `.env`; never hardcodes either connection
      string. Supports `--dry-run` to show local row counts without writing anything.
- [ ] Refresh cadence: still manual, as recommended for now (run `python scripts/push_snapshot.py`
      after a local ingestion run looks right). Not yet wired into `run_weekly_ingestion.sh`.
- [x] Document the flow for teammates: `docs/teammate-shared-database-setup.md` — how to get the
      Neon connection string, set `.env`, skip `docker compose up -d`/`alembic upgrade head`/
      `start_stack.sh`, and what "stale until the next push" means in practice.

## What changes for the apps themselves

- Nothing in `src/` needs to change. Every script and app already reads one `DATABASE_URL` from
  `.env` (`src/core/db/session.py`); a teammate or a deployed instance of the web app/demo just
  needs its own `.env` (or environment variable) pointing at the Neon connection string instead of
  `localhost:5432`.
- `alembic upgrade head` needs to run once against the new target to create the schema before the
  first snapshot push (or the first `pg_dump --schema-and-data` dump already includes the schema,
  making a separate migration run unnecessary — confirm which approach before scripting this).
- The demo app (`src/agent/demo_app.py`) and the main web app are otherwise unaffected — they
  already only read, never write, applications/decision data at request time.

## Explicitly out of scope for this plan

- **Hosting the web app/demo itself** (a server teammates or the public can open in a browser).
  This plan is the database only. A follow-up plan is needed once "going live" means more than
  "a shared database teammates' own local demo instances can point at."
- **Any cloud-side scheduling, cron, or scraping.** Per the owner's explicit choice above — all
  ingestion stays local, indefinitely, unless that decision changes.
- **Authentication/access control on the hosted database.** The data itself is public record and
  the repo is public, so a read-only connection string shared with teammates is being treated as
  acceptable for now; revisit if the hosted DB ever needs write access for more than one person
  (and definitely before anything public-facing connects directly to it, rather than through an
  app layer).

## Open questions for the owner

- Neon (recommended) vs. Supabase (same cost, same PostGIS support, but pauses after a week of
  inactivity) — any reason to prefer Supabase's extra features (e.g. its UI, or auth/storage if
  ever needed) enough to accept the pause risk?
- Full-replace refresh (simpler, momentary downtime) vs. incremental (more code, no downtime) —
  confirm full-replace is acceptable given the DB's small size and that "going live" isn't
  imminent yet.
- Manual refresh trigger vs. folding it into the existing weekly local ingestion script as one
  more step — start manual, or wire it in now?
