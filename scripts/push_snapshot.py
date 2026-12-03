"""Push a full-replace snapshot of the local database to the hosted read replica.

Ingestion always runs locally (see docs/superpowers/plans/2026-12-03-shared-database-hosting.md);
this script is the only thing that ever writes to the cloud target, and it writes a full replace
each run -- there is no partial/incremental mode, since the database is small enough (hundreds of
MB) that a full copy is fast and always exactly matches local.

Usage:
    python scripts/push_snapshot.py             # push to CLOUD_DATABASE_URL from .env
    python scripts/push_snapshot.py --dry-run   # show row counts without writing anything
"""

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import os

import sqlalchemy as sa
from sqlalchemy.orm import make_transient, sessionmaker

from sqlalchemy import inspect as sa_inspect

from src.core.db.session import engine as local_engine
from src.core.models.decision_document import DecisionDocument
from src.core.models.decision_item import DecisionItem
from src.core.models.dhlgh_application import DHLGHApplication

# Order matters: decision_items references decision_documents.id, decision_documents
# references dhlgh_applications.id. Push parents before children; truncate children
# before parents (reverse order) so foreign keys never point at a missing row mid-sync.
MODELS_IN_PUSH_ORDER = [DHLGHApplication, DecisionDocument, DecisionItem]

# Column names in the SELECT that are server-side GENERATED ALWAYS AS columns (e.g.
# decision_items.search_vector, a tsvector computed from text/reason_text). Postgres
# computes these itself on INSERT and rejects an explicit value for them -- fetching
# the row via the ORM still populates the attribute, so it must be cleared before the
# object is re-inserted on the cloud side.
GENERATED_COLUMNS = {DecisionItem: {"search_vector"}}

BATCH_SIZE = 500


def get_cloud_url() -> str:
    url = os.getenv("CLOUD_DATABASE_URL")
    if not url:
        raise SystemExit("CLOUD_DATABASE_URL is not set in .env -- see docs/superpowers/plans/2026-12-03-shared-database-hosting.md")
    return url


def row_counts(engine) -> dict[str, int]:
    counts = {}
    with engine.connect() as conn:
        for model in MODELS_IN_PUSH_ORDER:
            counts[model.__tablename__] = conn.execute(
                sa.select(sa.func.count()).select_from(model)
            ).scalar()
    return counts


def push(cloud_url: str) -> None:
    cloud_engine = sa.create_engine(cloud_url)
    CloudSession = sessionmaker(bind=cloud_engine)
    LocalSession = sessionmaker(bind=local_engine)

    with cloud_engine.connect() as conn:
        conn.execute(sa.text("CREATE EXTENSION IF NOT EXISTS postgis"))
        conn.commit()

    cloud = CloudSession()
    local = LocalSession()
    try:
        # Truncate children first (reverse push order), identity reset so a re-push
        # starts the same autoincrement/serial state as a fresh restore would.
        for model in reversed(MODELS_IN_PUSH_ORDER):
            cloud.execute(sa.text(f'TRUNCATE TABLE {model.__tablename__} RESTART IDENTITY CASCADE'))
        cloud.commit()

        for model in MODELS_IN_PUSH_ORDER:
            generated = GENERATED_COLUMNS.get(model, set())
            pushed = 0
            query = local.query(model).yield_per(BATCH_SIZE)
            batch = []
            for row in query:
                local.expunge(row)
                # expunge() alone leaves the row's SQLAlchemy state as "persistent, no
                # changes", since it still carries its local primary key -- bulk_save_objects
                # then silently no-ops it as an unchanged UPDATE target instead of inserting
                # it (a real bug caught by checking the pushed row count on the cloud side,
                # not by this script's own success message). make_transient() resets that
                # state so the row is treated as new and actually gets inserted.
                make_transient(row)
                for col in generated:
                    setattr(row, col, None)  # the cloud side computes this itself on INSERT
                batch.append(row)
                if len(batch) >= BATCH_SIZE:
                    cloud.bulk_save_objects(batch)
                    cloud.commit()
                    pushed += len(batch)
                    batch = []
            if batch:
                cloud.bulk_save_objects(batch)
                cloud.commit()
                pushed += len(batch)
            print(f"{model.__tablename__}: pushed {pushed} rows")
    finally:
        cloud.close()
        local.close()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--dry-run", action="store_true", help="Show local row counts without pushing")
    args = parser.parse_args()

    if args.dry_run:
        counts = row_counts(local_engine)
        print("Local row counts (would be pushed as a full replace):")
        for table, n in counts.items():
            print(f"  {table}: {n}")
        return

    cloud_url = get_cloud_url()
    print("Pushing full-replace snapshot to the hosted database...")
    push(cloud_url)
    print("Done.")


if __name__ == "__main__":
    main()
