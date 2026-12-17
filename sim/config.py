"""Loads sim/configs/assumptions.yaml: `base` plus the differences of one setting."""
import copy
from pathlib import Path

import yaml

PATH = Path(__file__).parent / "configs" / "assumptions.yaml"
REPLACE = {"peaks"}                                      # maps that a setting replaces as a whole


def _merge(a, b):
    out = copy.deepcopy(a)
    for k, v in b.items():
        nested = isinstance(v, dict) and isinstance(out.get(k), dict) and k not in REPLACE
        out[k] = _merge(out[k], v) if nested else copy.deepcopy(v)
    return out


def load(setting="base"):
    doc = yaml.safe_load(PATH.read_text(encoding="utf-8"))
    return doc["base"] if setting == "base" else _merge(doc["base"], doc["settings"][setting])


def settings():
    return ["base"] + list(yaml.safe_load(PATH.read_text(encoding="utf-8"))["settings"])
