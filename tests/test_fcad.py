"""Checks of the FCAD frames, the sequence scores and the weight selection on small hand-made data."""
import numpy as np
import pandas as pd
import pytest
import torch

from experiments.evaluate import GRID, best
from fcad import frames, sequence
from sim.attacks import TUNING
from sim.features import FEATURES
from sim.generator import DAY


def table(n_users, days, special=None, seed=0):
    r = np.random.default_rng(seed)
    rows = [dict(u=u, win=d, **{f: r.poisson(5) for f in FEATURES}) for d in range(days) for u in range(n_users)]
    t = pd.DataFrame(rows)
    t[FEATURES] = t[FEATURES].astype(float)
    if special:
        special(t)
    return t


def z(t, families, **kw):
    home = np.empty(sum(map(len, families)), int)
    for i, f in enumerate(families):
        home[f] = i
    return frames.deviations(t, home, families, DAY, 20, **kw)


def test_no_future_in_any_frame():
    fam = [[0, 1, 2], [3, 4, 5]]
    a = table(6, 30)
    b = a.copy()
    b.loc[b.win >= 25, FEATURES] = 500.0
    za, zb = z(a, fam), z(b, fam)
    early = (a.win < 25).to_numpy()
    for k in za:
        assert np.allclose(za[k][early], zb[k][early]), k


def test_own_window_does_not_change_family_reference():
    fam = [[0, 1, 2, 3]]
    a = table(4, 30)
    b = a.copy()
    row = ((b.u == 0) & (b.win == 29)).to_numpy()
    b.loc[row, "n_events"] = 60.0
    i, j = np.flatnonzero(row)[0], FEATURES.index("n_events")
    za, zb = z(a, fam)["family"], z(b, fam)["family"]
    assert zb[i, j] > za[i, j] + 1
    assert np.allclose(np.delete(za[i], j), np.delete(zb[i], j))


def test_family_frame_separates_unusual_relative_from_unusual_family():
    """Both users make the same jump. In family 1 everybody always behaves like that, in family 0 nobody does."""
    def busy(t):
        t.loc[t.u.isin(range(6, 12)), "g_messages"] += 60
        t.loc[(t.u == 0) & (t.win == 29), "g_messages"] = 65.0
    t = table(60, 30, busy)
    fam = [list(range(0, 6)), list(range(6, 12))] + [list(range(k, k + 6)) for k in range(12, 60, 6)]
    j = FEATURES.index("g_messages")
    at = lambda r, u: r[((t.u == u) & (t.win == 29)).to_numpy(), j][0]
    own = z(t, fam, pseudo=0.5)["family"]                # nearly the family's own statistics: clear separation
    assert at(own, 0) > 3 * max(at(own, 6), 0.3)
    half = z(t, fam)["family"]                           # K = 5 with 5 relatives: half population, so weaker but same order
    assert at(half, 0) > at(half, 6) > at(own, 6)


def test_strong_shrinkage_turns_the_family_frame_into_the_population_frame():
    t = table(12, 30)
    r = z(t, [list(range(6)), list(range(6, 12))], pseudo=1e9)
    assert np.allclose(r["family"], r["population"], atol=1e-4)


def test_single_member_falls_back_to_population():
    t = table(5, 30)
    r = z(t, [[0], [1, 2, 3, 4]], pseudo=0.0)
    u0 = (t.u == 0).to_numpy()
    assert np.allclose(r["family"][u0], r["population"][u0])


def test_median_matches_numpy():
    r = np.random.default_rng(1)
    a = r.normal(size=(50, 9, 3))
    a[r.random(a.shape) < 0.4] = np.nan
    cnt = (~np.isnan(a)).sum(1)
    want = np.nan_to_num(np.nanmedian(np.where(cnt[:, None] > 0, a, 0), axis=1))
    assert np.allclose(frames._median(a, cnt), want)


def events(n_users, n, seed=0):
    r = np.random.default_rng(seed)
    rows = [dict(u=u, t=t, type=i % 3, target=0) for u in range(n_users)
            for i, t in enumerate(np.cumsum(r.uniform(5, 40, n + u)))]
    return pd.DataFrame(rows)


def test_sequence_model_is_surprised_by_a_broken_pattern():
    ev = events(30, 200)
    bad = ev.copy()
    k = bad.index[(bad.u == 3)][150]
    bad.loc[k, "type"] = 9
    m = sequence.train(sequence.Stream(ev, 30), 0, length=32, epochs=15, lr=1e-2)
    s = sequence.Stream(bad, 30)
    nll, rank = sequence.surprise(m, s)
    at = np.flatnonzero(s.index == k)[0]
    assert nll[at] > 3 * nll.mean() and rank[at] >= 3


def test_surprise_does_not_depend_on_the_chunk_size():
    ev = events(7, 150)
    s = sequence.Stream(ev, 7)
    torch.manual_seed(0)
    m = sequence.NextEvent().eval()
    a, b = sequence.surprise(m, s, step=64)[0], sequence.surprise(m, s, step=17)[0]
    assert np.allclose(a, b, atol=1e-4)
    first = np.r_[True, s.u[1:] != s.u[:-1]]
    assert (a[~first] > 0).all() and (a[first] == 0).all()


@pytest.mark.parametrize("how,want", [("sum", 21.0), ("top5", 4.0)])
def test_per_window_aggregation(how, want):
    ev = pd.DataFrame(dict(u=0, t=np.arange(6) * 10.0, type=0, target=0))
    s = sequence.Stream(ev, 1)
    tab = pd.DataFrame(dict(u=[0], win=[0]))
    assert sequence.per_window(tab, s, np.arange(1, 7).astype(float), 3600, how)[0] == want


def test_left_out_scenario_never_influences_its_own_weights():
    r = np.random.default_rng(0)
    a = r.random((len(GRID), len(TUNING)))
    b = a.copy()
    b[:, 2] = r.random(len(GRID))
    everything = np.ones(len(GRID), bool)
    assert (best(a, everything, TUNING[2]) == best(b, everything, TUNING[2])).all()
