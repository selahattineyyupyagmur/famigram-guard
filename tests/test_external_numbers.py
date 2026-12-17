"""The fixed numbers of X1-X8 fit the schema, the rules and the received files. No detector is involved."""
from pathlib import Path

import pytest
import yaml

from sim.schema import TYPES

ROOT = Path(__file__).resolve().parents[1]
NUM = yaml.safe_load((ROOT / "scenarios/external/FIXED_NUMBERS.yaml").read_text(encoding="utf-8"))
IDS = [f"X{i}" for i in range(1, 9)]


def received(x):
    return yaml.safe_load((ROOT / f"scenarios/external/received/{x}.yaml").read_text(encoding="utf-8"))


def test_all_eight_are_there():
    assert [k for k in NUM if k != "version"] == IDS


@pytest.mark.parametrize("x", IDS)
def test_events_come_from_the_scenario(x):
    named = {e["type"] for e in received(x)["behaviour"]["events"]}
    cover = received(x)["behaviour"]["cover_activity"]
    for level in ("low", "medium", "high"):
        c = NUM[x][level]["counts"]
        assert set(c) <= set(TYPES) and all(isinstance(n, int) and n > 0 for n in c.values())
        assert all(k in named or k in cover for k in c), (x, level, set(c) - named)


@pytest.mark.parametrize("x", IDS)
def test_intensity_never_falls(x):
    a, b, c = (NUM[x][level] for level in ("low", "medium", "high"))
    for e in set(a["counts"]) | set(b["counts"]) | set(c["counts"]):
        n = [v["counts"].get(e, 0) for v in (a, b, c)]
        assert n == sorted(n), (x, e, n)
    assert a["repeat"] <= b["repeat"] <= c["repeat"]
