"""Checks that the simulator follows the frozen scenarios and the C1 plan."""
import hashlib
from pathlib import Path

import numpy as np
import pytest
import yaml

from experiments.run_dev import DEV_END, TRAIN_END, prepare
from sim import config
from sim.attacks import HELD_OUT, TUNING, HeldOutLocked, inject
from sim.features import label_windows, usual_hours, window_features
from sim.generator import DAY, simulate
from sim.schema import G, T, TYPES

ROOT = Path(__file__).parents[1]


@pytest.fixture(scope="module")
def run():
    return prepare("base", 0)


def episode(run, s, level):
    return next(e for e in run[2] if e.scenario == s and e.level == level)


def count(e, name):
    return int((e.frame().type == T[name]).sum())


@pytest.mark.parametrize("lst", ["FREEZE.sha256", "EXTERNAL.sha256", "EXTERNAL_NUMBERS.sha256"])
def test_frozen_files_unchanged(lst):
    for line in (ROOT / lst).read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        assert hashlib.sha256((ROOT / name.strip().lstrip("*")).read_bytes()).hexdigest() == digest, name


def test_event_types_are_the_frozen_schema():
    text = (ROOT / "schema/event_schema_v0.md").read_text(encoding="utf-8")
    assert [x for x in TYPES if f"`{x}`" not in text] == []


def test_external_scenarios_use_only_schema_events():
    for p in sorted((ROOT / "scenarios/external/received").glob("X*.yaml")):
        doc = yaml.safe_load(p.read_text(encoding="utf-8"))
        assert set(doc["intensities"]) == {"low", "medium", "high"}, p.name
        for e in doc["behaviour"]["events"]:
            assert e["type"] in T and e["target"] in G, (p.name, e)


def test_same_seed_same_data_other_seed_other_data():
    cfg = config.load("quiet")
    a, b, c = simulate(cfg, 5).events, simulate(cfg, 5).events, simulate(cfg, 6).events
    assert a.equals(b)
    assert len(a) != len(c)


@pytest.mark.parametrize("s", HELD_OUT + ["X1", "X8"])
def test_held_out_scenarios_are_locked(run, s):
    with pytest.raises(HeldOutLocked):
        inject(run[0], [s], np.arange(10), 28, 41, 1, 0)


def test_attacks_only_in_development_weeks_and_scored_families(run):
    w, ev, episodes, in_score = run
    a = ev[ev.attack]
    assert a.t.min() >= TRAIN_END * DAY and a.t.max() < DEV_END * DAY
    assert in_score[a.u.unique()].all()
    assert ev.t.max() < DEV_END * DAY                    # weeks 7-8 never reach the evaluation
    assert len({e.user for e in episodes}) == len(episodes)


def test_family_rules(run):
    w = run[0]
    sizes = [len(f) for f in w.families]
    assert min(sizes) >= 2 and max(sizes) <= 30
    assert max(len(f) for f in w.fams_of) <= 15
    admin_only = np.isin(w.events.type, [T["family_member_remove"], T["family_role_change"],
                                         T["family_settings_change"]])
    assert w.is_admin[w.events.u[admin_only]].all()


def test_nobody_targets_himself(run):
    ev = run[1]
    x = ev[(ev.tgt >= 0) & (ev.target == G["family_member"])]
    assert (x.tgt != x.u).all()


@pytest.mark.parametrize("level,n", [("low", 60), ("medium", 450), ("high", 3600)])
def test_s1_numbers(run, level, n):
    e = episode(run, "S1", level)
    f = e.frame()
    assert f[f.type == T["profile_view"]].tgt.nunique() == n


@pytest.mark.parametrize("level,dm,people,region", [("low", 5, 3, 0), ("medium", 20, 8, 1), ("high", 60, 99, 1)])
def test_s2_numbers(run, level, dm, people, region):
    e = episode(run, "S2", level)
    f = e.frame()
    assert count(e, "dm_send") == dm
    assert f[f.type == T["dm_send"]].tgt.nunique() <= people
    assert count(e, "device_new") == 1 and count(e, "signin_region_change") == region
    assert count(e, "family_invite_send") == (10 if level == "high" else 0)


@pytest.mark.parametrize("level,posts,comments,fams", [("low", 10, 20, 2), ("medium", 40, 100, 5), ("high", 150, 400, 15)])
def test_s3_numbers(run, level, posts, comments, fams):
    e = episode(run, "S3", level)
    f = e.frame()
    assert (count(e, "post_create"), count(e, "comment_create"), count(e, "upload_finalize")) == (posts, comments, posts)
    assert f[f.type == T["post_create"]].f.nunique() == fams


@pytest.mark.parametrize("s,name,numbers", [("S5", "game_score_write", (3, 15, 60)), ("S8", "active_ping", (10, 42, 100))])
def test_s5_s8_numbers(run, s, name, numbers):
    assert tuple(count(episode(run, s, lv), name) for lv in ("low", "medium", "high")) == numbers


def test_s6_numbers_for_both_variants(run):
    for e in (e for e in run[2] if e.scenario == "S6"):
        n = count(e, "family_join_request") + count(e, "family_invite_send")
        assert n == {"low": 5, "medium": 25, "high": 100}[e.level]


def test_missing_heartbeat_is_no_giveaway():
    """In version 1 every normal score had a recent ping and no forged one had: one rule separated them (docs/S5_ARTEFACT.md)."""
    w, ev, _, _ = prepare("base", 0)
    n = ev[~ev.attack]
    day = (n.t // DAY).astype(int)
    pinged = set(zip(n.u[n.type == T["active_ping"]], day[n.type == T["active_ping"]]))
    score = n.type == T["game_score_write"]
    without = np.mean([(u, d) not in pinged for u, d in zip(n.u[score], day[score])])
    assert 0.08 < without < 0.25


def test_s8_stays_in_the_night(run):
    for e in (e for e in run[2] if e.scenario == "S8"):
        assert ((e.frame().t % DAY) < 5.02 * 3600).all()


@pytest.mark.parametrize("size", [3600, DAY])
def test_labels_cover_every_attack_event(run, size):
    w, ev, episodes, _ = run
    dev = ev[ev.t >= TRAIN_END * DAY]
    tab = label_windows(window_features(dev, size, usual_hours(ev[ev.t < TRAIN_END * DAY], w.n_users)), episodes, size)
    marked = set(zip(tab.u[tab.scenario != ""], tab.win[tab.scenario != ""]))
    a = dev[dev.attack]
    assert set(zip(a.u, (a.t // size).astype(int))) <= marked
    assert set(tab.scenario) == {""} | set(TUNING)
    assert tab.n_events.sum() == len(dev)
