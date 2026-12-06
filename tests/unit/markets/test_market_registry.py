from src.markets.registry import _load_market_registry, derive_market_entities


class FakeApplication:
    def __init__(self, planning_authority: str):
        self.planning_authority = planning_authority


def test_galway_city_and_county_regressions():
    assert derive_market_entities(FakeApplication("Galway City Council")) == ["GALWAY_CITY"]
    assert derive_market_entities(FakeApplication("Galway County Council")) == ["GALWAY_COUNTY"]


def test_clare_county_council_maps_to_empty_list():
    assert derive_market_entities(FakeApplication("Clare County Council")) == []


def test_unrecognized_authority_maps_to_empty_list():
    assert derive_market_entities(FakeApplication("Cork County Council")) == []
    assert derive_market_entities(FakeApplication("")) == []


def test_repeated_calls_return_consistent_results_and_fresh_lists():
    first = derive_market_entities(FakeApplication("Galway City Council"))
    assert first == ["GALWAY_CITY"]

    # Mutating the returned list must not poison the cached registry.
    first.append("MUTATED")

    second = derive_market_entities(FakeApplication("Galway City Council"))
    assert second == ["GALWAY_CITY"]
    assert derive_market_entities(FakeApplication("Clare County Council")) == []
    assert derive_market_entities(FakeApplication("Galway County Council")) == ["GALWAY_COUNTY"]


def test_registry_supports_multi_market_region_config(tmp_path):
    (tmp_path / "demo").mkdir()
    (tmp_path / "demo" / "county.yaml").write_text(
        'planning_authority: "Demo County Council"\n'
        'market_entity:\n'
        '  - DEMO_METRO\n'
        '  - DEMO_COUNTY\n',
        encoding="utf-8",
    )
    registry = _load_market_registry(tmp_path)
    assert registry["Demo County Council"] == ("DEMO_METRO", "DEMO_COUNTY")
