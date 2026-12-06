from datetime import date
from pathlib import Path

from src.pipelines.discover import load_region_config
from src.sources.clare.county.scraper import ClareCountyScraper

REPO_ROOT = Path(__file__).resolve().parents[3]
CONFIG_PATH = REPO_ROOT / "config" / "clare" / "county.yaml"

SAMPLE_HTML = """
<html><body>
<table>
  <thead><tr><th>Week Number</th><th>Date</th><th>File(s)</th></tr></thead>
  <tbody>
    <tr>
      <td>Week 48</td>
      <td>29 November, 2026</td>
      <td>
        <ul>
          <li><a href="/sites/default/files/planning-notices-lists/2026-48/Received291126.pdf">Received for week ending 29th November 2026</a></li>
          <li><a href="/sites/default/files/planning-notices-lists/2026-48/Granted291126.pdf">Granted for week ending 29th November 2026</a></li>
          <li><a href="/sites/default/files/planning-notices-lists/2026-48/Furtherinforec291126.pdf">Further Information Received</a></li>
          <li><a href="/sites/default/files/planning-notices-lists/2026-48/Furtherinforeq291126.pdf">Further Information Requested</a></li>
          <li><a href="/sites/default/files/planning-notices-lists/2026-48/AppealLodged291126.pdf">Appeals Lodged</a></li>
          <li><a href="/sites/default/files/planning-notices-lists/2026-48/ReceivedREDIII291126.pdf">Received REDIII</a></li>
        </ul>
      </td>
    </tr>
    <tr>
      <td>Week 3</td>
      <td>16 January, 2026</td>
      <td>
        <ul>
          <li><a href="/sites/default/files/planning-notices-lists/2026-03/received-for-week-ending-16th-january-2026-59444.pdf">Received</a></li>
          <li><a href="/sites/default/files/planning-notices-lists/2026-03/further-information-received-for-week-ending-16th-january-2026-59438.pdf">FI Received</a></li>
          <li><a href="/sites/default/files/planning-notices-lists/2026-03/decisions-notified-by-an-coimisi-n-plean-la-for-week-ending-16th-january-2026-59435.pdf">Decisions Notified</a></li>
          <li><a href="/sites/default/files/planning-notices-lists/2026-03/rediii-completenesscheck-for-week-ending-16thjanuary-2026-59445.pdf">REDIII CompletenessCheck</a></li>
        </ul>
      </td>
    </tr>
  </tbody>
</table>
</body></html>
"""


def test_parse_listing_html_classifies_modern_and_legacy_filenames(tmp_path):
    config = load_region_config(CONFIG_PATH)
    scraper = ClareCountyScraper(region_config=config, temp_dir=tmp_path)
    items = scraper._parse_listing_html(SAMPLE_HTML, base_url=config["base_url"])

    by_filename = {item["filename"]: item for item in items}

    # REDIII files must be excluded by pdf_exclude_patterns
    assert "ReceivedREDIII291126.pdf" not in by_filename
    assert "rediii-completenesscheck-for-week-ending-16thjanuary-2026-59445.pdf" not in by_filename

    assert by_filename["Received291126.pdf"]["source_type"] == "received"
    assert by_filename["Received291126.pdf"]["year"] == 2026
    assert by_filename["Received291126.pdf"]["week_number"] == 48
    assert by_filename["Received291126.pdf"]["week_ending"] == "2026-11-29"
    assert by_filename["Received291126.pdf"]["url"] == (
        "https://www.clarecoco.ie/sites/default/files/planning-notices-lists/2026-48/Received291126.pdf"
    )

    assert by_filename["Granted291126.pdf"]["source_type"] == "granted"
    assert by_filename["Furtherinforec291126.pdf"]["source_type"] == "further_recd"
    assert by_filename["Furtherinforeq291126.pdf"]["source_type"] == "further_reqd"
    assert by_filename["AppealLodged291126.pdf"]["source_type"] == "appeals_lodged"

    # Legacy slugified filenames — critically, further-information-received
    # must NOT misclassify as plain "received".
    assert by_filename["received-for-week-ending-16th-january-2026-59444.pdf"]["source_type"] == "received"
    assert by_filename["further-information-received-for-week-ending-16th-january-2026-59438.pdf"]["source_type"] == "further_recd"
    assert by_filename["decisions-notified-by-an-coimisi-n-plean-la-for-week-ending-16th-january-2026-59435.pdf"]["source_type"] == "decisions_notified"


def test_match_source_type_handles_typos_and_duplicate_suffixes():
    config = load_region_config(CONFIG_PATH)
    patterns = config["pdf_patterns"]
    exclude = config["pdf_exclude_patterns"]

    assert ClareCountyScraper._match_source_type(
        "further-information-recevied-for-week-ending-18th-july-2025-58270.pdf",
        patterns,
        exclude,
    ) == "further_recd"
    assert ClareCountyScraper._match_source_type(
        "AppealLodged230126_0_0.pdf", patterns, exclude
    ) == "appeals_lodged"
    assert ClareCountyScraper._match_source_type(
        "Received160826_0.pdf", patterns, exclude
    ) == "received"
    assert ClareCountyScraper._match_source_type(
        "ReceivedREDIII291126.pdf", patterns, exclude
    ) is None


def test_build_local_path_uses_year_and_zero_padded_week(tmp_path):
    config = load_region_config(CONFIG_PATH)
    scraper = ClareCountyScraper(region_config=config, temp_dir=tmp_path)
    path = scraper._build_local_path({
        "filename": "Received291126.pdf",
        "year": 2026,
        "week_number": 4,
    })
    assert path == tmp_path / "2026" / "week-04" / "Received291126.pdf"


def test_years_to_query_covers_lookback_range():
    years = ClareCountyScraper._years_to_query(date(2026, 12, 6), date(2024, 11, 20))
    assert years == [2026, 2025, 2024]
