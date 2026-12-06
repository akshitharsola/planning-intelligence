"""
Market-entity derivation registry.

Loads per-council market memberships from `config/<county>/<region>.yaml`
(keyed by `planning_authority` -> `market_entity` list) rather than hardcoding
per-council predicates. Metro/commuter-shed derivation is deliberately NOT
wired in here yet — `src/markets/galway/metro.py` remains a stub pending the
2026-06-25 commuter-shed discussion's open questions (spec section 10).
"""

from functools import lru_cache
from pathlib import Path

from src.pipelines.discover import load_region_config

_CONFIG_ROOT = Path(__file__).resolve().parents[2] / "config"


@lru_cache(maxsize=4)
def _load_market_registry(config_root: Path = _CONFIG_ROOT) -> dict[str, tuple[str, ...]]:
    registry: dict[str, tuple[str, ...]] = {}
    for cfg_path in sorted(config_root.glob("*/*.yaml")):
        cfg = load_region_config(cfg_path)
        if not isinstance(cfg, dict):
            continue
        authority = cfg.get("planning_authority")
        if not isinstance(authority, str) or not authority.strip():
            continue
        raw_entities = cfg.get("market_entity") or []
        if isinstance(raw_entities, str):
            entities = (raw_entities,)
        else:
            entities = tuple(str(e) for e in raw_entities if e)
        registry[authority.strip()] = entities
    return registry


def derive_market_entities(application) -> list[str]:
    authority = getattr(application, "planning_authority", None)
    if not isinstance(authority, str) or not authority.strip():
        return []
    registry = _load_market_registry()
    return list(registry.get(authority.strip(), ()))
