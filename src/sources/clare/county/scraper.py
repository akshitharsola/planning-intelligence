"""
Clare County Council weekly planning lists scraper.

Scrapes the server-rendered Drupal Views table on clarecoco.ie's planning-lists
page (filterable by year via `?pnl_year=YYYY`) and downloads weekly PDF lists
into `temp_dir`. Plain HTTP + BeautifulSoup; no browser automation needed.
"""

import logging
import re
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Optional
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from src.sources.base.source import BaseSource

logger = logging.getLogger(__name__)

_PATH_WEEK_RE = re.compile(r"/planning-notices-lists/(\d{4})-(\d{1,2})/([^/?#]+)$")
_WEEK_CELL_RE = re.compile(r"week\s+(\d{1,2})", re.IGNORECASE)


class ClareCountyScraper(BaseSource):
    def discover(self, today: Optional[date] = None) -> list[dict]:
        """Discover available weekly planning-list PDFs within lookback_months."""
        ref_date = today or date.today()
        lookback_months = self.region_config.get("lookback_months", 12)
        cutoff = ref_date - timedelta(days=lookback_months * 31)
        years = self._years_to_query(ref_date, cutoff)

        weekly_list_url = self.region_config["weekly_list_url"]
        base_url = self.region_config.get("base_url", "https://www.clarecoco.ie")

        sess = self._build_session()
        links: list[dict] = []
        seen_urls: set[str] = set()
        try:
            for year in years:
                resp = sess.get(
                    weekly_list_url,
                    params={"pnl_year": str(year)},
                    timeout=30,
                )
                resp.raise_for_status()
                for item in self._parse_listing_html(resp.text, base_url=base_url):
                    if item["url"] in seen_urls:
                        continue
                    week_ending = item.get("week_ending")
                    if week_ending:
                        if date.fromisoformat(week_ending) < cutoff:
                            continue
                    elif item.get("year") and item["year"] < cutoff.year:
                        continue
                    seen_urls.add(item["url"])
                    links.append(item)
        finally:
            sess.close()

        return links

    def acquire(self, items: list[dict]) -> list[Path]:
        """Download the discovered PDFs into self.temp_dir, returning saved paths."""
        sess = self._build_session()
        saved: list[Path] = []
        try:
            for link in items:
                local_path = self._build_local_path(link)
                local_path.parent.mkdir(parents=True, exist_ok=True)
                resp = sess.get(link["url"], timeout=60)
                resp.raise_for_status()
                if resp.content[:4] == b"%PDF":
                    local_path.write_bytes(resp.content)
                    saved.append(local_path)
                else:
                    logger.error(
                        "Response for %s is not a PDF (status=%s)",
                        link["filename"],
                        resp.status_code,
                    )
        finally:
            sess.close()
        return saved

    def _parse_listing_html(self, html: str, base_url: str) -> list[dict]:
        """Extract matched PDF link metadata from the Clare planning-lists HTML."""
        soup = BeautifulSoup(html, "html.parser")
        pdf_patterns = self.region_config.get("pdf_patterns", {})
        exclude_patterns = self.region_config.get("pdf_exclude_patterns", [])

        items: list[dict] = []
        table = soup.find("table")
        rows = table.find_all("tr") if table else []

        for tr in rows:
            cells = tr.find_all("td")
            if not cells:
                continue

            row_week = self._parse_week_cell(cells[0].get_text(" ", strip=True))
            row_date = (
                self._parse_date_cell(cells[1].get_text(" ", strip=True))
                if len(cells) > 1
                else None
            )

            for a in tr.find_all("a", href=True):
                href = a["href"].strip()
                if not href.lower().endswith(".pdf"):
                    continue

                full_url = urljoin(base_url, href)
                parsed_path = urlparse(full_url).path
                filename = Path(parsed_path).name

                source_type = self._match_source_type(
                    filename, pdf_patterns, exclude_patterns
                )
                if source_type is None:
                    continue

                year, week_num = self._extract_year_week(
                    parsed_path, fallback_date=row_date, fallback_week=row_week
                )
                items.append({
                    "url": full_url,
                    "filename": filename,
                    "source_type": source_type,
                    "year": year,
                    "week_number": week_num,
                    "week_ending": row_date.isoformat() if row_date else None,
                    "link_text": a.get_text(" ", strip=True),
                })

        return items

    def _build_local_path(self, link: dict) -> Path:
        year = str(link.get("year") or "unknown")
        week_num = link.get("week_number")
        week_dir = f"week-{int(week_num):02d}" if week_num is not None else "week-unknown"
        return self.temp_dir / year / week_dir / link["filename"]

    @staticmethod
    def _match_source_type(
        filename: str,
        pdf_patterns: dict[str, list[str]],
        exclude_patterns: Optional[list[str]] = None,
    ) -> Optional[str]:
        lower = filename.lower()
        for excl in exclude_patterns or []:
            if excl.lower() in lower:
                return None
        for source_type, substrings in pdf_patterns.items():
            if any(s.lower() in lower for s in substrings):
                return source_type
        return None

    @staticmethod
    def _years_to_query(ref_date: date, cutoff: date) -> list[int]:
        return list(range(ref_date.year, cutoff.year - 1, -1))

    @staticmethod
    def _parse_week_cell(text: str) -> Optional[int]:
        m = _WEEK_CELL_RE.search(text or "")
        return int(m.group(1)) if m else None

    @staticmethod
    def _parse_date_cell(text: str) -> Optional[date]:
        cleaned = re.sub(r"\s+", " ", (text or "").strip())
        for fmt in ("%d %B, %Y", "%d %B %Y", "%d/%m/%Y"):
            try:
                return datetime.strptime(cleaned, fmt).date()
            except ValueError:
                continue
        return None

    @staticmethod
    def _extract_year_week(
        url_path: str,
        fallback_date: Optional[date],
        fallback_week: Optional[int],
    ) -> tuple[Optional[int], Optional[int]]:
        m = _PATH_WEEK_RE.search(url_path)
        if m:
            return int(m.group(1)), int(m.group(2))
        year = fallback_date.year if fallback_date else None
        return year, fallback_week

    @staticmethod
    def _build_session() -> requests.Session:
        session = requests.Session()
        session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/122.0.0.0 Safari/537.36"
            ),
        })
        retry = Retry(
            total=3,
            backoff_factor=0.5,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET"],
        )
        adapter = HTTPAdapter(max_retries=retry)
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        return session
