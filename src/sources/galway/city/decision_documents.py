"""City document fetcher for Galway City Council decision notices (idocsweb).

Galway City's document viewer (galwaycity.eplanning.ie/idocsweb) is a stateless
ASP.NET WebForms app with no session cookie: every request carries its own
__VIEWSTATE/__EVENTVALIDATION tokens. Reaching the file listing for an
application ref requires a two-step postback against its copyright-agreement
page (check the "I Agree" box, then submit "View Files") before
listFiles.aspx becomes reachable. Automating this accept-flow was confirmed
with the project owner (2026-12-03): it is a standard, non-destructive access
gate equivalent to a cookie-consent banner, not a real legal-agreement flow,
and both County's and City's scrapers click through their own site's gate
unattended.

Each stored document then needs two more hops: ViewFiles.aspx?docid=<id>
embeds a ViewPdf.aspx?file=<uuid>.pdf URL inside its own __VIEWSTATE blob
(not in visible HTML -- it's read client-side via an iframe, so has to be
pulled out of the base64 payload by regex instead), and ViewPdf.aspx itself
is a browser-detection wrapper whose body embeds the real path,
./files/<uuid>.pdf, relative to the idocsweb/ root.
"""

from dataclasses import dataclass
import http.cookiejar
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable, Optional

logger_name = __name__

import logging

logger = logging.getLogger(logger_name)

DEFAULT_USER_AGENT = "planning-intelligence (planning data research bot)"
BASE_URL = "https://galwaycity.eplanning.ie/idocsweb"

WANTED_DOC_TYPES = {
    "notification of decision": "notification_of_decision",
    "final grant": "final_grant",
}

# "Notification of Decision Letter to third parties" must not match
# "notification of decision" -- excluded explicitly rather than relying on
# WANTED_DOC_TYPES substring matching alone.
EXCLUDED_LABEL_SUBSTRINGS = ("third parties",)


class ListFetchError(Exception):
    """The document list page could not be reached (timeouts, server errors, or
    the copyright-accept postback failed). Deliberately not a RuntimeError:
    RuntimeError aborts the whole run, while this only fails the one application.
    """


@dataclass(frozen=True)
class DocLink:
    council_doc_id: str
    doc_type: str
    url: str


def _extract_viewstate_fields(html: str) -> tuple[str, str, str]:
    vs = re.search(r'id="__VIEWSTATE" value="([^"]*)"', html)
    vsg = re.search(r'id="__VIEWSTATEGENERATOR" value="([^"]*)"', html)
    ev = re.search(r'id="__EVENTVALIDATION" value="([^"]*)"', html)
    if not vs:
        raise ListFetchError("could not find __VIEWSTATE in idocsweb response")
    return vs.group(1), vsg.group(1) if vsg else "", ev.group(1) if ev else ""


def list_decision_docs(html: str, ref: str) -> list[DocLink]:
    """Parse the listFiles.aspx document table and extract decision document links.

    Filters to notification_of_decision and final_grant only.
    """
    docs: list[DocLink] = []

    for row_match in re.finditer(r"<tr[^>]*>(.*?)</tr>", html, re.S | re.I):
        row = row_match.group(1)
        cells = re.findall(r"<td[^>]*>(.*?)</td>", row, re.S | re.I)
        if len(cells) < 5:
            continue

        label_raw = re.sub(r"<[^>]+>", " ", cells[0])
        label = re.sub(r"\s+", " ", label_raw).strip().lower()
        if any(ex in label for ex in EXCLUDED_LABEL_SUBSTRINGS):
            continue

        doc_type_key = None
        for want_label, normalized_key in WANTED_DOC_TYPES.items():
            if want_label in label:
                doc_type_key = normalized_key
                break
        if not doc_type_key:
            continue

        docid_match = re.search(r"docid=(\d+)", cells[4])
        if not docid_match:
            continue
        council_doc_id = docid_match.group(1)

        doc_url = f"{BASE_URL}/ViewFiles.aspx?docid={council_doc_id}&format=djvu"
        docs.append(DocLink(council_doc_id=council_doc_id, doc_type=doc_type_key, url=doc_url))

    return docs


class CityDocFetcher:
    """Polite fetcher for Galway City Council decision notices via idocsweb."""

    def __init__(
        self,
        min_interval: float = 1.0,
        user_agent: str = DEFAULT_USER_AGENT,
        opener: Any = None,
        clock: Callable[[], float] = time.time,
        sleep: Callable[[float], None] = time.sleep,
        timeout: float = 30.0,
        max_retries: int = 2,
    ):
        self.min_interval = min_interval
        self.user_agent = user_agent
        self.clock = clock
        self.sleep = sleep
        self.timeout = timeout
        self.max_retries = max_retries
        self._last_request_time: float = 0.0

        if opener is not None:
            self._opener = opener
        else:
            cookie_jar = http.cookiejar.CookieJar()
            self._opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cookie_jar))

    def _rate_limit(self) -> None:
        now = self.clock()
        elapsed = now - self._last_request_time
        if elapsed < self.min_interval and self._last_request_time > 0.0:
            self.sleep(self.min_interval - elapsed)
        self._last_request_time = self.clock()

    def _get(self, url: str, referer: Optional[str] = None) -> Optional[bytes]:
        return self._request(url, referer=referer)

    def _post(self, url: str, form: list[tuple[str, str]], referer: Optional[str] = None) -> Optional[bytes]:
        body = urllib.parse.urlencode(form).encode()
        return self._request(url, referer=referer, data=body)

    def _request(self, url: str, referer: Optional[str] = None, data: Optional[bytes] = None) -> Optional[bytes]:
        headers = {"User-Agent": self.user_agent}
        if referer:
            headers["Referer"] = referer
        if data is not None:
            headers["Content-Type"] = "application/x-www-form-urlencoded"

        req = urllib.request.Request(url, data=data, headers=headers)
        attempt = 0
        while attempt <= self.max_retries:
            self._rate_limit()
            try:
                with self._opener.open(req, timeout=self.timeout) as resp:
                    return resp.read()
            except urllib.error.HTTPError as e:
                if e.code in (403, 429):
                    logger.error("HTTP %d received for %s - stopping immediately", e.code, url)
                    raise RuntimeError(f"HTTP {e.code} received from council server: aborting run") from e
                attempt += 1
                if attempt > self.max_retries:
                    logger.warning("HTTP fetch failed after %d attempts for %s: %s", attempt, url, e)
                    return None
                self.sleep(0.5 * (2 ** (attempt - 1)))
            except (urllib.error.URLError, TimeoutError, OSError) as e:
                attempt += 1
                if attempt > self.max_retries:
                    logger.warning("HTTP fetch failed after %d attempts for %s: %s", attempt, url, e)
                    return None
                self.sleep(0.5 * (2 ** (attempt - 1)))
            except Exception as e:
                logger.error("Unexpected error fetching %s: %s", url, e)
                return None
        return None

    def list_decision_docs(self, html: str, ref: str) -> list[DocLink]:
        return list_decision_docs(html, ref)

    def fetch_list(self, ref: str) -> str:
        """Fetch the HTML document list page for an application ref.

        Runs the two-step copyright-accept postback first (no session cookie
        is issued, so this repeats on every call), then returns listFiles.aspx.
        Raises ListFetchError when any step fails, so the failure is counted
        instead of looking like an application with no documents.
        """
        clean_ref = ref.replace("/", "")
        copy_url = f"{BASE_URL}/Copyright.aspx?catalog=planning&id={clean_ref}"

        html_bytes = self._get(copy_url)
        if html_bytes is None:
            raise ListFetchError(f"could not fetch copyright page for {ref}")
        html = html_bytes.decode("utf-8", "replace")
        vs, vsg, ev = _extract_viewstate_fields(html)

        step2_bytes = self._post(
            copy_url,
            [
                ("__EVENTTARGET", "chkAgree"),
                ("__EVENTARGUMENT", ""),
                ("__LASTFOCUS", ""),
                ("__VIEWSTATE", vs),
                ("__VIEWSTATEGENERATOR", vsg),
                ("__EVENTVALIDATION", ev),
                ("chkAgree", "on"),
            ],
            referer=copy_url,
        )
        if step2_bytes is None:
            raise ListFetchError(f"copyright accept (step 1) failed for {ref}")
        step2_html = step2_bytes.decode("utf-8", "replace")
        vs2, vsg2, ev2 = _extract_viewstate_fields(step2_html)

        step3_bytes = self._post(
            copy_url,
            [
                ("__EVENTTARGET", ""),
                ("__EVENTARGUMENT", ""),
                ("__LASTFOCUS", ""),
                ("__VIEWSTATE", vs2),
                ("__VIEWSTATEGENERATOR", vsg2),
                ("__EVENTVALIDATION", ev2),
                ("chkAgree", "on"),
                ("btnViewFiles", "View Files"),
            ],
            referer=copy_url,
        )
        if step3_bytes is None:
            raise ListFetchError(f"copyright accept (step 2) failed for {ref}")

        html = step3_bytes.decode("utf-8", "replace")
        if "Planning Application" not in html and "listFiles" not in html.lower():
            # Still on the copyright page, or an unrecognized response: the
            # application likely doesn't exist in idocsweb.
            return ""
        return html

    def fetch_pdf(self, link: DocLink) -> Optional[bytes]:
        """Fetch PDF bytes for a DocLink. Returns None if the final body does
        not start with %PDF.

        Follows ViewFiles.aspx -> (regex out of its __VIEWSTATE) ViewPdf.aspx
        -> (regex out of its HTML body) idocsweb/files/<uuid>.pdf.
        """
        ref_match = re.search(r"id=(\d+)", link.url)
        vf_bytes = self._get(link.url)
        if not vf_bytes:
            return None
        vf_html = vf_bytes.decode("utf-8", "replace")

        vs_match = re.search(r'id="__VIEWSTATE" value="([^"]*)"', vf_html)
        if not vs_match:
            return None
        import base64

        try:
            decoded = base64.b64decode(vs_match.group(1) + "===")
        except Exception:
            return None
        pdf_ref_match = re.search(rb"ViewPdf\.aspx\?count=\d+&file=[a-f0-9-]+\.pdf", decoded)
        if not pdf_ref_match:
            return None
        pdf_rel = pdf_ref_match.group(0).decode("ascii")

        viewpdf_url = f"{BASE_URL}/{pdf_rel}"
        viewpdf_bytes = self._get(viewpdf_url, referer=link.url)
        if not viewpdf_bytes:
            return None
        if viewpdf_bytes.startswith(b"%PDF"):
            return viewpdf_bytes
        viewpdf_html = viewpdf_bytes.decode("utf-8", "replace")

        file_match = re.search(r'\.\\files\\([a-f0-9-]+\.pdf)', viewpdf_html)
        if not file_match:
            return None
        final_url = f"{BASE_URL}/files/{file_match.group(1)}"
        pdf_bytes = self._get(final_url, referer=viewpdf_url)
        if not pdf_bytes or not pdf_bytes.startswith(b"%PDF"):
            return None
        return pdf_bytes

    def fetch_eplanning_condition_count(self, ref: str) -> Optional[int]:
        """Fetch condition count stated on ePlanning summary page, mirroring
        CountyDocFetcher's fallback. Best-effort: returns None on any failure
        rather than raising, since this is only a fallback when a notice's
        own stated count can't be parsed.
        """
        clean_ref = ref.replace("/", "")
        url = f"https://www.eplanning.ie/GalwayCity/AppFileRefDetails/{clean_ref}/0"
        data = self._get(url)
        if not data:
            return None
        text = data.decode("utf-8", "replace")
        cleaned_text = re.sub(r"<[^>]+>|\s+", " ", text)
        m = re.search(r"Number of Conditions:\s*(\d+)", cleaned_text, re.I)
        return int(m.group(1)) if m else None
