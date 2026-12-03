import base64
from pathlib import Path

import pytest

from src.sources.galway.city.decision_documents import (
    CityDocFetcher,
    DocLink,
    ListFetchError,
    list_decision_docs,
)

FIXTURES_DIR = Path(__file__).resolve().parents[2] / "fixtures"


def read_fixture(name: str) -> str:
    return (FIXTURES_DIR / name).read_text(encoding="utf-8")


def test_list_decision_docs_filters_types_and_excludes_third_parties():
    html = read_fixture("galway_city_doc_list.html")
    docs = list_decision_docs(html, ref="2660338")

    # The real fixture has both "Notification of Decision" (included) and
    # "Notification of Decision Letter to third parties" (excluded).
    assert len(docs) == 1
    doc = docs[0]
    assert doc.council_doc_id == "673222"
    assert doc.doc_type == "notification_of_decision"
    assert doc.url == "https://galwaycity.eplanning.ie/idocsweb/ViewFiles.aspx?docid=673222&format=djvu"


def test_list_decision_docs_final_grant():
    html = """
    <table>
      <tr><td>Final Grant</td><td>&nbsp;</td><td>1</td><td>10 Kb</td>
          <td><a href="ViewFiles.aspx?docid=111&amp;format=djvu">View</a></td></tr>
      <tr><td>Notification of Decision</td><td>&nbsp;</td><td>1</td><td>10 Kb</td>
          <td><a href="ViewFiles.aspx?docid=222&amp;format=djvu">View</a></td></tr>
      <tr><td>Notification of Decision Letter to third parties</td><td>&nbsp;</td><td>1</td><td>10 Kb</td>
          <td><a href="ViewFiles.aspx?docid=333&amp;format=djvu">View</a></td></tr>
    </table>
    """
    docs = list_decision_docs(html, ref="123")
    ids = {d.council_doc_id for d in docs}
    assert ids == {"111", "222"}


class FakeOpener:
    """Simulates the idocsweb hop sequence by URL/body pattern."""

    def __init__(self, listfiles_html: str, viewfiles_html: str, viewpdf_html: str, pdf_bytes: bytes):
        self.listfiles_html = listfiles_html
        self.viewfiles_html = viewfiles_html
        self.viewpdf_html = viewpdf_html
        self.pdf_bytes = pdf_bytes
        self.requests: list[str] = []

    def open(self, req, timeout=None):
        url = req.full_url
        self.requests.append(url)

        class FakeResp:
            def __init__(self, data: bytes):
                self.data = data

            def read(self):
                return self.data

            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

        if "Copyright.aspx" in url and req.data is None:
            body = f"""
            <input type="hidden" name="__VIEWSTATE" id="__VIEWSTATE" value="VS1" />
            <input type="hidden" name="__VIEWSTATEGENERATOR" id="__VIEWSTATEGENERATOR" value="GEN1" />
            <input type="hidden" name="__EVENTVALIDATION" id="__EVENTVALIDATION" value="EV1" />
            <input id="chkAgree" type="checkbox" name="chkAgree" />
            """.encode()
            return FakeResp(body)
        if "Copyright.aspx" in url and req.data is not None:
            decoded = req.data.decode()
            if "chkAgree=on" in decoded and "btnViewFiles" not in decoded:
                body = f"""
                <input type="hidden" name="__VIEWSTATE" id="__VIEWSTATE" value="VS2" />
                <input type="hidden" name="__VIEWSTATEGENERATOR" id="__VIEWSTATEGENERATOR" value="GEN2" />
                <input type="hidden" name="__EVENTVALIDATION" id="__EVENTVALIDATION" value="EV2" />
                <input id="chkAgree" type="checkbox" name="chkAgree" checked="checked" />
                <input type="submit" name="btnViewFiles" value="View Files" />
                """.encode()
                return FakeResp(body)
            if "btnViewFiles" in decoded:
                return FakeResp(self.listfiles_html.encode())
        if "ViewFiles.aspx" in url:
            return FakeResp(self.viewfiles_html.encode())
        if "ViewPdf.aspx" in url:
            return FakeResp(self.viewpdf_html.encode())
        if "/files/" in url and url.endswith(".pdf"):
            return FakeResp(self.pdf_bytes)
        raise AssertionError(f"unexpected URL in FakeOpener: {url}")


def _viewfiles_html_with_pdf_ref(pdf_ref: str) -> str:
    # The real ViewFiles.aspx response embeds "ViewPdf.aspx?count=1&file=<uuid>.pdf"
    # inside its base64-encoded __VIEWSTATE, not in visible HTML.
    padding = "A" * 40
    fake_viewstate_payload = f"{padding}{pdf_ref}{padding}".encode()
    vs_b64 = base64.b64encode(fake_viewstate_payload).decode()
    return f'<input type="hidden" name="__VIEWSTATE" id="__VIEWSTATE" value="{vs_b64}" />'


def test_fetch_list_runs_two_step_copyright_postback_and_returns_listfiles_html():
    listfiles_html = "<html>Planning Application listFiles content</html>"
    opener = FakeOpener(listfiles_html, "", "", b"")
    fetcher = CityDocFetcher(opener=opener, sleep=lambda s: None)

    html = fetcher.fetch_list("2660338")

    assert html == listfiles_html
    # First GET to Copyright.aspx, then two POSTs (chkAgree, then btnViewFiles)
    assert sum("Copyright.aspx" in u for u in opener.requests) == 3


def test_fetch_pdf_follows_viewfiles_to_viewpdf_to_files():
    pdf_ref = "ViewPdf.aspx?count=1&file=4b240a95-d52b-4527-9caf-ac657e6fa207.pdf"
    viewfiles_html = _viewfiles_html_with_pdf_ref(pdf_ref)
    viewpdf_html = '<iframe id="theFrame" src=".\\files\\4b240a95-d52b-4527-9caf-ac657e6fa207.pdf#view=fit"></iframe>'
    pdf_bytes = b"%PDF-1.7 fake content"

    opener = FakeOpener("", viewfiles_html, viewpdf_html, pdf_bytes)
    fetcher = CityDocFetcher(opener=opener, sleep=lambda s: None)
    link = DocLink(
        council_doc_id="673222",
        doc_type="notification_of_decision",
        url="https://galwaycity.eplanning.ie/idocsweb/ViewFiles.aspx?docid=673222&format=djvu",
    )

    result = fetcher.fetch_pdf(link)

    assert result == pdf_bytes


def test_fetch_pdf_returns_none_when_no_text_layer_in_viewstate():
    viewfiles_html = '<input type="hidden" name="__VIEWSTATE" id="__VIEWSTATE" value="bm90aGluZyB1c2VmdWw=" />'
    opener = FakeOpener("", viewfiles_html, "", b"")
    fetcher = CityDocFetcher(opener=opener, sleep=lambda s: None)
    link = DocLink(
        council_doc_id="673222",
        doc_type="notification_of_decision",
        url="https://galwaycity.eplanning.ie/idocsweb/ViewFiles.aspx?docid=673222&format=djvu",
    )

    assert fetcher.fetch_pdf(link) is None


def test_fetch_list_raises_when_copyright_page_cannot_be_fetched():
    class TimeoutOpener:
        def open(self, req, timeout=None):
            import urllib.error

            raise urllib.error.URLError("timed out")

    fetcher = CityDocFetcher(opener=TimeoutOpener(), sleep=lambda s: None)
    with pytest.raises(ListFetchError):
        fetcher.fetch_list("2660338")
    assert not issubclass(ListFetchError, RuntimeError)


def test_rate_limiter_spaces_requests():
    current_time = [100.0]
    sleep_calls = []

    def fake_clock():
        return current_time[0]

    def fake_sleep(duration):
        sleep_calls.append(duration)
        current_time[0] += duration

    class FakeSimpleOpener:
        def open(self, req, timeout=None):
            class FakeResp:
                def read(self):
                    return b"<html>dummy</html>"

                def __enter__(self):
                    return self

                def __exit__(self, *args):
                    pass

            return FakeResp()

    fetcher = CityDocFetcher(
        min_interval=1.0,
        opener=FakeSimpleOpener(),
        clock=fake_clock,
        sleep=fake_sleep,
    )

    fetcher._get("https://galwaycity.eplanning.ie/idocsweb/x")
    assert len(sleep_calls) == 0

    current_time[0] += 0.2
    fetcher._get("https://galwaycity.eplanning.ie/idocsweb/y")
    assert len(sleep_calls) == 1
    assert pytest.approx(sleep_calls[0], 0.01) == 0.8
