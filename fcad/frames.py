"""The three reference frames of FCAD (fcad/METHOD.md, steps 1-4)."""
import numpy as np

from sim.features import FEATURES
from sim.generator import DAY

TWO_SIDED = np.array([f in ("gap_median", "gap_cv", "read_write") for f in FEATURES])
LOGS = np.array([f.startswith(("n_", "g_", "distinct")) for f in FEATURES])
K0 = 5.0


def matrix(tab):
    a = tab[FEATURES].to_numpy(float).copy()
    a[:, LOGS] = np.log1p(a[:, LOGS])
    return a


def deviations(tab, home, families, window, train_end_day, half_life=7.0, pseudo=5.0):
    """z-scores of every row against the population, self and family frames: dict name -> array [rows, features].

    `tab` holds all windows of all users from day 0 in any order. Only windows before train_end_day define the population.
    """
    x = matrix(tab)
    u, win = tab.u.to_numpy(), tab.win.to_numpy()
    tr = x[win < train_end_day * DAY // window]
    m_pop = np.nanmedian(tr, 0)
    s_pop = np.maximum(np.maximum(1.4826 * np.nanmedian(np.abs(tr - m_pop), 0), 0.5 * np.nanstd(tr, 0)), 1e-3)
    v_pop = s_pop ** 2
    n_u, n_f = len(home), len(FEATURES)
    size = max(len(f) for f in families)
    member = np.full((len(families), size), n_u)          # index n_u = empty place
    for i, f in enumerate(families):
        own = [v for v in f if home[v] == i]
        member[i, : len(own)] = own
    decay = 0.5 ** (window / DAY / half_life)
    w0 = np.zeros((n_u + 1, n_f))                          # weighted count, sum, sum of squares per user and feature
    s1, s2 = np.zeros_like(w0), np.zeros_like(w0)
    z = {k: np.zeros_like(x) for k in ("population", "self", "family")}
    z["population"] = (x - m_pop) / s_pop
    order = np.argsort(win, kind="stable")
    cuts = np.flatnonzero(np.diff(win[order])) + 1
    last = None
    for rows in np.split(order, cuts):
        now = win[rows[0]]
        if last is not None:
            f = decay ** (now - last)
            w0 *= f
            s1 *= f
            s2 *= f
        last = now
        r, uu = x[rows], u[rows]
        # self: only earlier windows
        n = w0[uu]
        mu = (s1[uu] + K0 * m_pop) / (n + K0)
        var = (s2[uu] + K0 * (v_pop + m_pop ** 2)) / (n + K0) - mu ** 2
        z["self"][rows] = (r - mu) / np.sqrt(np.maximum(var, 0.05 * v_pop))
        ok = ~np.isnan(r)                                  # add the current windows
        w0[uu] += ok
        s1[uu] += np.where(ok, r, 0)
        s2[uu] += np.where(ok, r * r, 0)
        # family: other members, current window included
        peers = member[home[uu]]
        pn = w0[peers]
        valid = (pn > 0.5) & (peers != uu[:, None])[:, :, None] & (peers < n_u)[:, :, None]
        with np.errstate(invalid="ignore", divide="ignore"):
            pm = np.where(valid, s1[peers] / pn, np.nan)
            pv = np.where(valid, np.maximum(s2[peers] / pn - pm ** 2, 0), np.nan)
        cnt = valid.sum(1)
        centre = _median(pm, cnt)
        spread = (1.4826 * _median(np.abs(pm - centre[:, None]), cnt)) ** 2 + _median(pv, cnt)
        lam = cnt / np.maximum(cnt + pseudo, 1e-9)
        lam = np.where(cnt == 0, 0, lam)
        mu = np.where(cnt > 0, lam * np.nan_to_num(centre), 0) + (1 - lam) * m_pop
        var = np.where(cnt > 0, lam * np.nan_to_num(spread), 0) + (1 - lam) * v_pop
        z["family"][rows] = (r - mu) / np.sqrt(np.maximum(var, 0.05 * v_pop))
    return {k: np.nan_to_num(np.where(TWO_SIDED, np.abs(v), np.maximum(v, 0))) for k, v in z.items()}


def _median(a, cnt):
    """Median over axis 1 ignoring NaN; 0 where nothing is valid."""
    s = np.sort(a, axis=1)                                 # NaN last
    lo = np.maximum((cnt - 1) // 2, 0)[:, None]
    hi = np.maximum(cnt // 2, 0)[:, None]
    return np.nan_to_num((np.take_along_axis(s, lo, 1) + np.take_along_axis(s, np.minimum(hi, s.shape[1] - 1), 1))[:, 0] / 2)


def top3(z):
    return np.sort(z, axis=1)[:, -3:].mean(1)
