import pytest

from src.core.normalization.location import extract_eircode


@pytest.mark.parametrize(
    "text,expected",
    [
        # Galway H91 regressions
        ("...Threadneedle Road Galway H91WE0R", "H91WE0R"),
        ("...Threadneedle Road Galway H91 WE0R", "H91WE0R"),
        ("...Salthill Galway h91we0r", "H91WE0R"),  # lowercase input
        ("EOD on 17/133 ... H91 1X08", "H91 1X08".replace(" ", "")),
        ("Extension at Barna Galway H91 X2PY", "H91X2PY"),
        # Clare (real Eircodes from Received291126.pdf / Furtherinforeq291126.pdf)
        ("7 Cathedral Court Ennis Co. Clare V95 YF25", "V95YF25"),
        ("Newpark Sixmilebridge Co. Clare v95 kc3d", "V95KC3D"),
        ("Ballycasey Shannon Co. Clare V14 XW20", "V14XW20"),
        ("Ardnacrusha Co. Clare V94 HTT8", "V94HTT8"),
        # Other Irish counties (general routing-key coverage, incl. Dublin D6W)
        ("Kildare Street Dublin D02 X285", "D02X285"),
        ("Templeogue Dublin D6W X2PY", "D6WX2PY"),
        ("Patrick Street Cork T12 R293", "T12R293"),
        # Negative / false-positive guards
        ("No eircode in this description at all", ""),
        ("", ""),
        ("H91 xyz is incomplete", ""),  # only 3 chars after H91, not 4
        ("Partial H9WE0R is not valid (only one digit)", ""),
        ("access off N67 road to site", ""),
        ("off N67 part of lands at Lahinch", ""),
        ("works along N67 2026 road upgrade scheme", ""),
        ("adjacent to M18 link road", ""),
        ("permission ref 26/60792 for dwelling", ""),
        ("file number P2412345 on site", ""),
        ("plot A12B34567 in residential estate", ""),
        ("unit B2C 1234 industrial park", ""),
    ],
)
def test_extract_eircode(text, expected):
    assert extract_eircode(text) == expected


def test_extract_eircode_from_county_style_location_field():
    # County's Location field rarely has one, but when it does (9 of 20,805
    # live rows), it must still be found the same way as City's.
    assert extract_eircode("Shanbally, Craughwell, H91X3PN") == "H91X3PN"
