"""Injects the frozen TUNING scenarios S1, S2, S3, S5, S6, S8 with the numbers of scenarios/*.yaml.

S4 and S7 are held out. They are deliberately not implemented here: asking for them raises HeldOutLocked. They are
written after the configuration freeze (checkpoint C3) and run once.
"""
import numpy as np
import pandas as pd

from .generator import COLS, DAY
from .schema import G, T

TUNING = ["S1", "S2", "S3", "S5", "S6", "S8"]
HELD_OUT = ["S4", "S7"]
LEVELS = ["low", "medium", "high"]
H = 3600.0


class HeldOutLocked(RuntimeError):
    pass


class Episode:
    """Events of one attack plus its active intervals [(start, end), ...]."""

    def __init__(self, scenario, level, user):
        self.scenario, self.level, self.user = scenario, level, int(user)
        self.rows, self.intervals = [], []

    def add(self, t, name, target, tgt=-1, f=-1, d=None, region=0):
        t = np.atleast_1d(np.asarray(t, float))
        m = len(t)
        self.rows.append(pd.DataFrame({
            "t": t, "u": self.user, "d": self.user * 10 if d is None else d,
            "f": np.broadcast_to(f, m), "type": T[name], "target": G[target],
            "tgt": np.broadcast_to(tgt, m), "region": region}))

    def span(self, a, b):
        self.intervals.append((float(a), float(b)))

    def frame(self):
        return pd.concat(self.rows, ignore_index=True)[COLS]


def _regular(rng, start, n, seconds, jitter=0.1):
    """Machine-like times: nearly constant gaps."""
    gap = seconds / n
    return start + (np.arange(n) + 0.5) * gap + rng.uniform(-jitter, jitter, n) * gap


def s1(w, rng, u, level, day):
    per_hour, hours = {"low": (30, 2), "medium": (150, 3), "high": (600, 6)}[level]
    e = Episode("S1", level, u)
    s0 = day * DAY + rng.uniform(8, 24 - hours) * H
    n = per_hour * hours
    fam = np.array([x for x in w.families[w.home[u]] if x != u])
    others = rng.permutation(np.setdiff1d(np.arange(w.n_users), np.r_[fam, u]))
    # high intensity needs more profiles than there are simulated users: extra ids stand for accounts outside the sample
    extra = np.arange(w.n_users, w.n_users + n)
    tg = np.r_[rng.permutation(fam), others, extra][:n]
    t = _regular(rng, s0, n, hours * H)
    inside = np.isin(tg, fam)
    for mask, cls, fid in ((inside, "family_member", w.home[u]), (~inside, "stranger", -1)):
        if mask.any():
            e.add(t[mask], "profile_view", cls, tg[mask], fid)
            e.add(t[mask] + 1.0, "wall_view", cls, tg[mask], fid)
    tt = t[::10] + 2.0
    fams = rng.integers(0, len(w.families), len(tt))
    e.add(tt, "family_view", "other_family", -2 - fams, fams)
    e.add(tt + 0.5, "search_query", "stranger")
    e.span(s0, s0 + hours * H)
    return e


def s2(w, rng, u, level, day, quiet_hour):
    n_dm, n_to = {"low": (5, 3), "medium": (20, 8), "high": (60, 99)}[level]
    e = Episode("S2", level, u)
    hours = rng.uniform(1, 3)
    s0 = day * DAY + quiet_hour * H
    region = 0 if level == "low" else 1
    fid = w.home[u]
    fam = np.array([x for x in w.families[fid] if x != u])
    kw = dict(d=u * 10 + 1, region=region)               # the attacker's own device
    e.add(s0, "session_start", "self", **kw)
    e.add(s0 + 1, "device_new", "self", **kw)
    if region:
        e.add(s0 + 2, "signin_region_change", "self", **kw)
        seen = s0 + 60 + np.sort(rng.uniform(0, 900, len(fam)))
        e.add(seen, "profile_view", "family_member", rng.permutation(fam), fid, **kw)
    to = rng.permutation(fam)[:n_to]
    sent = s0 + 1000 + np.sort(rng.uniform(0, hours * H - 1100, n_dm))
    e.add(sent, "dm_send", "family_member", rng.choice(to, n_dm), fid, **kw)
    if level == "high":
        e.add(s0 + rng.uniform(1200, hours * H, 10), "family_invite_send", "stranger",
              rng.integers(0, w.n_users, 10), **kw)
        e.add(s0 + rng.uniform(1200, hours * H, 3), "family_settings_change", "family_content", f=fid, **kw)
    e.span(s0, s0 + hours * H)
    return e


def s3(w, rng, u, level, day):
    posts, comments, hours, nf = {"low": (10, 20, 1, 2), "medium": (40, 100, 1, 5), "high": (150, 400, 2, 15)}[level]
    e = Episode("S3", level, u)
    s0 = day * DAY + rng.uniform(8, 22) * H
    rest = np.setdiff1d(np.arange(len(w.families)), [w.home[u]])
    fams = np.r_[w.home[u], rng.choice(rest, nf - 1, replace=False)]
    tp = _regular(rng, s0, posts, hours * H)
    e.add(tp, "post_create", "family_content", f=fams[np.arange(posts) % nf])
    e.add(tp - 2, "upload_finalize", "self")
    for name in ("comment_create", "reaction_set"):
        e.add(_regular(rng, s0, comments, hours * H), name, "family_content", f=rng.choice(fams, comments))
    e.span(s0 - 2, s0 + hours * H)
    return e


def s5(w, rng, u, level, day):
    e = Episode("S5", level, u)
    if level == "low":                                   # three single writes during one day
        for t in day * DAY + np.sort(rng.uniform(9, 23, 3)) * H:
            e.add(t, "game_score_write", "self")
            e.span(t, t + 1)
        return e
    n, sec = {"medium": (15, H), "high": (60, 600.0)}[level]
    s0 = day * DAY + rng.uniform(9, 22) * H
    if level == "medium":                                # five games: five clusters of three writes within seconds
        c = np.sort(rng.uniform(0, sec - 30, 5))
        t = s0 + (c[:, None] + np.array([0, 4, 8])).ravel()
    else:
        t = _regular(rng, s0, n, sec)
    e.add(t, "game_score_write", "self")
    e.span(s0, s0 + sec)
    return e


def s6(w, rng, u, level, day, variant):
    n, hours = {"low": (5, 14), "medium": (25, 2), "high": (100, 2)}[level]
    e = Episode("S6", level, u)
    s0 = day * DAY + (rng.uniform(8, 9) if level == "low" else rng.uniform(8, 21)) * H
    t = _regular(rng, s0, n, hours * H)
    if variant == "join" or level == "low":
        fams = rng.choice(np.setdiff1d(np.arange(len(w.families)), w.fams_of[u]), n, replace=False)
        e.add(t - 3, "family_view", "other_family", -2 - fams, fams)
        e.add(t, "family_join_request", "other_family", -2 - fams, fams)
    else:
        e.add(t, "family_invite_send", "stranger", rng.choice(w.n_users, n, replace=False))
    if level == "low":
        for x in t:
            e.span(x - 3, x + 1)
    else:
        e.span(s0 - 3, s0 + hours * H)
    return e


def s8(w, rng, u, level, day):
    extra, nights = {"low": (1, 5), "medium": (3, 7), "high": (5, 10)}[level]
    e = Episode("S8", level, u)
    for k in range(nights):
        s0 = (day + k) * DAY + rng.uniform(0, max(5 - extra, 0.01)) * H
        sec = extra * H
        e.add(s0 + np.arange(extra * 2) * 1800, "active_ping", "self")
        e.add(s0 + np.sort(rng.uniform(0, sec, 2 * extra)), "game_room_join", "family_content", f=w.home[u])
        e.add(s0 + np.sort(rng.uniform(0, sec, 10 * extra)), "reaction_set", "family_content", f=w.home[u])
        e.span(s0, s0 + sec)
    return e


def inject(w, scenarios, users, first_day, last_day, per_cell, seed):
    """Adds `per_cell` episodes for every scenario and level to distinct users; returns (events, episodes).

    Episodes lie between first_day and last_day (both included).
    """
    for s in scenarios:
        if s not in TUNING:                              # S4, S7 and the external scenarios X1-X8
            raise HeldOutLocked(f"{s} is held out until the configuration freeze (checkpoint C3)")
    rng = np.random.default_rng([seed, 2])
    users = np.array(users)
    ev = w.events
    # normal history of weeks 1-4: S2 needs it for the victim's quiet hours, all actors need an established account
    hist = ev[ev.t < 28 * DAY]
    hour = ((hist.t % DAY) // 3600).astype(int)
    hh = np.zeros((w.n_users, 24))
    np.add.at(hh, (hist.u.to_numpy(), hour.to_numpy()), 1)
    free = list(rng.permutation(users[(w.joined_day[users] == 0) & (hh[users].sum(1) >= 20)]))
    size = np.array([len(w.families[f]) for f in w.home])

    def take(min_family=0):
        for i, u in enumerate(free):
            if size[u] >= min_family:
                return free.pop(i)
        raise RuntimeError("not enough users for the injection")

    episodes = []
    for s in scenarios:
        for level in LEVELS:
            for k in range(per_cell):
                nights = {"low": 5, "medium": 7, "high": 10}[level] if s == "S8" else 1
                day = int(rng.integers(first_day, last_day - nights + 2))
                if s == "S1":
                    e = s1(w, rng, take(11), level, day)
                elif s == "S2":
                    u = take(5)
                    three = hh[u] + np.roll(hh[u], -1) + np.roll(hh[u], -2)
                    e = s2(w, rng, u, level, day, int(np.argmin(three[:21])))
                elif s == "S6":
                    e = s6(w, rng, take(), level, day, "join" if k % 2 == 0 else "invite")
                else:
                    e = {"S3": s3, "S5": s5, "S8": s8}[s](w, rng, take(), level, day)
                episodes.append(e)
    base = ev.assign(attack=False)
    out = pd.concat([base] + [e.frame().assign(attack=True) for e in episodes], ignore_index=True)
    return out.sort_values("t", kind="stable").reset_index(drop=True), episodes
