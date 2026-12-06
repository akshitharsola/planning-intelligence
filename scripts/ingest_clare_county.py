"""
Clare County ingestion CLI: discover -> acquire -> parse -> normalize ->
resolve -> publish against the live clarecoco.ie weekly-list source, using
per-file ingestion tracking so re-runs skip already-processed PDFs. Mirrors
scripts/ingest_galway_city.py's structure for the pdf_table_lines family.
"""

import argparse
import logging
from pathlib import Path

from src.core.db.session import SessionLocal
from src.core.ingestion_state import is_file_ingested, mark_file_ingested
from src.parsers.pdf_lines.clare_county import extract_planning_table
from src.pipelines.discover import load_region_config
from src.pipelines.normalize import is_plausible_application_row, normalize_row
from src.pipelines.publish import publish
from src.pipelines.resolve import resolve_and_upsert
from src.sources.clare.county.scraper import ClareCountyScraper

logger = logging.getLogger(__name__)

REGION = "clare_county"
CONFIG_PATH = Path("config/clare/county.yaml")


def run_county_ingestion(dry_run: bool = False, max_files: int | None = None) -> dict:
    session = SessionLocal()
    try:
        region_config = load_region_config(CONFIG_PATH)
        scraper = ClareCountyScraper(region_config=region_config, temp_dir=Path("data/clare/county/raw"))

        links = scraper.discover()
        skipped = 0
        to_acquire = []
        for link in links:
            if is_file_ingested(session, REGION, link["filename"]):
                skipped += 1
            else:
                to_acquire.append(link)

        if max_files is not None:
            to_acquire = to_acquire[:max_files]

        ingested = 0
        failed = 0
        rejected = 0

        if to_acquire:
            local_paths = scraper.acquire(to_acquire)
            # acquire() doesn't report source_type back; re-pair by filename.
            by_filename = {link["filename"]: link for link in to_acquire}

            for local_path in local_paths:
                link = by_filename.get(local_path.name)
                source_type = link["source_type"] if link else None
                if source_type is None:
                    logger.warning(
                        "Could not determine source_type for file=%s; skipping.",
                        local_path.name,
                    )
                    continue

                rows = extract_planning_table(local_path, region_config["column_map"])

                file_failed = 0
                for row in rows:
                    try:
                        app_create = normalize_row(
                            row,
                            source_type=source_type,
                            region_config=region_config,
                            source_file=local_path.name,
                        )
                        if not is_plausible_application_row(app_create):
                            rejected += 1
                            logger.warning(
                                "Rejected implausible row region=%s file=%s "
                                "file_number=%r applicant=%r",
                                REGION, local_path.name, row.get("file_number"),
                                row.get("applicant"),
                            )
                            continue
                        if not dry_run:
                            resolve_and_upsert(session, app_create)
                        ingested += 1
                    except Exception as exc:
                        failed += 1
                        file_failed += 1
                        logger.error(
                            "Failed to ingest Clare row region=%s file=%s row=%s: %s",
                            REGION, local_path.name, row.get("file_number"), exc,
                        )

                if not dry_run and file_failed == 0:
                    mark_file_ingested(session, REGION, local_path.name)

        if not dry_run:
            publish(session, region=REGION, rows_ingested=ingested, parse_errors=failed)
            session.commit()

        logger.info(
            "Clare County ingestion run complete: discovered=%d skipped_already_ingested=%d "
            "attempted=%d ingested=%d rejected=%d failed=%d dry_run=%s",
            len(links), skipped, len(to_acquire), ingested, rejected, failed, dry_run,
        )

        return {
            "discovered": len(links),
            "skipped_already_ingested": skipped,
            "attempted": len(to_acquire),
            "ingested": ingested,
            "rejected": rejected,
            "failed": failed,
        }
    finally:
        session.close()


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    parser = argparse.ArgumentParser(description="Ingest Clare County planning applications.")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--max-files", type=int, default=None,
                         help="Cap how many not-yet-ingested files to acquire this run.")
    args = parser.parse_args()

    result = run_county_ingestion(dry_run=args.dry_run, max_files=args.max_files)
    print(result)


if __name__ == "__main__":
    main()
