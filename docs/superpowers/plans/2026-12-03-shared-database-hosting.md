# Shared database hosting (teammate access / going live)

**Goal:** Right now the entire project (web app, agent demo, ingestion scripts) only ever talks to
a Postgres+PostGIS container running locally via `docker compose`, on one machine. A teammate
cannot query it; nothing deployed can reach it; if this machine is off, there is no data. Scope
how to give the data a real, shared home — without taking on ongoing hosting cost for the scraping
itself.

**Status:** Not started. Written after the owner asked where the data physically lives, having
noticed the demo only works locally.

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

- [ ] Decide refresh mechanism: `pg_dump` (schema + data) from the local Postgres, `pg_restore`
      (or `psql < dump.sql`) into the cloud target. This is a standard, well-understood Postgres
      operation — no custom tooling needed, just a documented command and a place to run it from
      (locally, by hand or via a small script, triggered manually after a local ingestion run)
- [ ] Decide refresh granularity: **full replace** (drop/recreate everything from a fresh dump
      each time — simplest, guarantees the cloud copy exactly matches local, but briefly
      unavailable mid-restore) vs. **incremental sync** (only push rows changed since last push —
      more code, no downtime, but needs a way to track what's new, e.g. a `synced_at` column or
      comparing `ingested_files`/watermark state). Recommend starting with full replace given the
      database's small size (158MB restores in seconds, not minutes) — revisit only if downtime
      during a refresh becomes a real problem
- [ ] Write the actual refresh script (e.g. `scripts/push_snapshot.sh`): `pg_dump` from
      `$DATABASE_URL` (local), restore into a new `$CLOUD_DATABASE_URL` env var — never hardcode
      either connection string in a committed file
- [ ] Decide refresh cadence: manual (owner runs the script after checking local ingestion looks
      right) vs. a simple reminder/checklist step added to `run_weekly_ingestion.sh`'s existing
      weekly cadence. Recommend manual for now, given "going live" isn't happening yet — automate
      once there's an actual live audience depending on freshness
- [ ] Document the whole flow in `docs/` (where `DATABASE_URL` vs. the cloud target differ, how to
      run a refresh, what "stale until the next push" means for anyone using the hosted copy)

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
