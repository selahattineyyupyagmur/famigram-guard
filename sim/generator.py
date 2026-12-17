"""Famigram-Sim: normal behaviour of family networks as schema events (no attacks here).

One seed controls the population and every random draw. Times are seconds since the local midnight that starts
day 0 (a Monday).
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd

from .schema import DEFAULT_TARGET, G, PERSON_TARGET, T, TYPES

DAY = 86400
COLS = ["t", "u", "d", "f", "type", "target", "tgt", "region"]


@dataclass
class World:
    cfg: dict
    seed: int
    families: list          # list of np.array of user ids
    home: np.ndarray        # user -> home family
    fams_of: list           # user -> list of families
    is_admin: np.ndarray
    rate: np.ndarray        # mean sessions per day
    utype: np.ndarray       # 0 light, 1 regular, 2 heavy
    joined_day: np.ndarray
    events: pd.DataFrame = None

    @property
    def n_users(self):
        return len(self.home)

    @property
    def days(self):
        return self.cfg["calendar"]["weeks"] * 7


def _population(cfg, rng):
    p = cfg["population"]
    buckets = [tuple(map(int, k.split("-"))) for k in p["family_size_pmf"]]
    probs = np.array(list(p["family_size_pmf"].values()), float)
    pick = rng.choice(len(buckets), p["families"], p=probs / probs.sum())
    sizes = np.array([rng.integers(buckets[b][0], buckets[b][1] + 1) for b in pick])
    home = np.repeat(np.arange(len(sizes)), sizes)
    n = len(home)
    families = [list(np.flatnonzero(home == f)) for f in range(len(sizes))]
    fams_of = [[int(f)] for f in home]
    is_admin = np.zeros(n, bool)
    for members in families:
        k = max(1, round(len(members) / p["members_per_admin"]))
        is_admin[members[:k]] = True
    for u in np.flatnonzero(rng.random(n) < p["second_family_share"]):
        f = int(rng.integers(len(sizes)))
        if f != home[u] and len(families[f]) < 30:
            families[f].append(int(u))
            fams_of[u].append(f)
    return [np.array(m) for m in families], home, fams_of, is_admin


def _hours(rng, peak, sd, outside, n):
    h = np.where(rng.random(n) < outside, rng.uniform(8, 23.5, n), rng.normal(peak, sd, n))
    return np.mod(h, 24)


def simulate(cfg, seed):
    rng = np.random.default_rng([seed, 1])
    families, home, fams_of, is_admin = _population(cfg, rng)
    n, days = len(home), cfg["calendar"]["weeks"] * 7
    act = cfg["activity"]
    shares = np.array([v["share"] for v in act["types"].values()], float)
    means = np.array([v["sessions_per_day"] for v in act["types"].values()], float)
    utype = rng.choice(len(shares), n, p=shares / shares.sum())
    fam_mult = np.exp(rng.normal(0, act["family_sigma"], len(families)) - act["family_sigma"] ** 2 / 2)
    usr_mult = np.exp(rng.normal(0, act["user_sigma"], n) - act["user_sigma"] ** 2 / 2)
    rate = means[utype] * usr_mult * fam_mult[home]
    midway = rng.random(n) < cfg["population"]["joins_midway_share"]
    joined = np.where(midway, rng.integers(7, days - 7, n), 0)
    w = World(cfg, seed, families, home, fams_of, is_admin, rate, utype, joined)

    rhythm = cfg["daily_rhythm"]
    peaks = np.array(list(rhythm["peaks"]), float)
    pw = np.array(list(rhythm["peaks"].values()), float)
    peak = rng.choice(peaks, n, p=pw / pw.sum())

    # sessions: user x day Poisson
    weekday = np.arange(days) % 7
    day_mult = np.where(weekday >= 5, cfg["calendar"]["weekend_factor"], 1.0)
    bursts = cfg["benign_bursts"]
    fam_day = rng.random((len(families), days)) < bursts["family_day_per_family_day"]
    lam = rate[:, None] * day_mult[None, :] * np.where(fam_day[home], 2.0, 1.0)
    lam = np.where(np.arange(days)[None, :] < joined[:, None], 0, lam)
    cnt = rng.poisson(lam)
    su, sday = np.nonzero(cnt)
    rep = cnt[su, sday]
    su, sday = np.repeat(su, rep), np.repeat(sday, rep)
    ns = len(su)
    s = cfg["session"]
    hours = _hours(rng, peak[su], rhythm["sd_hours"], rhythm["share_outside_peak"], ns)
    start = sday * DAY + hours * 3600
    minutes = np.clip(np.exp(rng.normal(np.log(s["median_minutes"]), s["sigma"], ns)), 0.5, s["max_minutes"])
    nev = 1 + rng.poisson(minutes * s["events_per_minute"])

    # personal event mix
    mix = {**cfg["event_mix"], **cfg["admin_event_mix"]}
    names = list(mix)
    base = np.array([mix[k] for k in names], float)
    admin_only = np.array([k in cfg["admin_event_mix"] for k in names])
    taste = rng.gamma(np.maximum(base / base.sum() * act["personal_taste"], 1e-3), 1.0, (n, len(names)))
    taste = np.where(admin_only[None, :] & ~is_admin[:, None], 0, taste)
    taste /= taste.sum(1, keepdims=True)
    cum = taste.cumsum(1)

    # events inside sessions with irregular gaps
    sid = np.repeat(np.arange(ns), nev)
    gaps = np.exp(rng.normal(0, s["gap_sigma"], len(sid)))
    c = np.cumsum(gaps)
    first = np.r_[0, np.cumsum(nev)[:-1]]
    pos = c - np.repeat(c[first] - gaps[first], nev)
    total = np.repeat(pos[np.cumsum(nev) - 1], nev)
    ev_t = start[sid] + pos / total * minutes[sid] * 60
    ev_u = su[sid]
    k = (rng.random(len(sid))[:, None] > cum[ev_u]).sum(1).clip(0, len(names) - 1)
    ids = np.array([T[x] for x in names])
    ty = ids[k]
    parts = [(ev_t, ev_u, ty)]

    # pings: one per started 30 minutes of foreground use
    npg = np.ceil(minutes / 30).astype(int)
    psid = np.repeat(np.arange(ns), npg)
    idx = np.arange(len(psid)) - np.repeat(np.r_[0, np.cumsum(npg)[:-1]], npg)
    parts.append((start[psid] + idx * 1800, su[psid], np.full(len(psid), T["active_ping"])))

    # uploads that belong to posts and stories
    d = cfg["derived"]
    up = (ty == T["post_create"]) & (rng.random(len(ty)) < d["upload_per_post"]) | (ty == T["story_create"])
    parts.append((ev_t[up] - rng.uniform(3, 20, up.sum()), ev_u[up], np.full(up.sum(), T["upload_finalize"])))
    de = (ty == T["post_delete"]) & (rng.random(len(ty)) < d["upload_per_post"])
    parts.append((ev_t[de] + rng.uniform(1, 5, de.sum()), ev_u[de], np.full(de.sum(), T["upload_delete"])))

    # sign-ins, new devices, trips
    re = rng.random(ns) < d["relogin_per_session"]
    parts.append((start[re] - 5, su[re], np.full(re.sum(), T["session_start"])))
    for p_day, types_ in ((d["new_device_per_day"], ("session_start", "device_new")),
                          (d["region_change_per_day"], ("session_start", "signin_region_change"))):
        uu, dd = np.nonzero(rng.random((n, days)) < p_day)
        tt = dd * DAY + _hours(rng, peak[uu], 2.5, 0.3, len(uu)) * 3600
        for j, name in enumerate(types_):
            parts.append((tt + j, uu, np.full(len(uu), T[name])))

    parts += _benign_bursts(w, rng, bursts, fam_day, peak)

    t = np.concatenate([p[0] for p in parts])
    u = np.concatenate([p[1] for p in parts]).astype(np.int64)
    ty = np.concatenate([p[2] for p in parts]).astype(np.int64)
    keep = (t >= joined[u] * DAY) & (t < days * DAY)
    w.events = _targets(w, rng, t[keep], u[keep], ty[keep])
    # The heartbeat is reported by the phone, so it can be missing. Own random stream: every other event stays the same.
    r2 = np.random.default_rng([seed, 6])
    silent = (r2.random(n) < d["users_without_heartbeat"])[:, None] | (r2.random((n, days)) < d["heartbeat_lost_per_user_day"])
    ev = w.events
    lost = (ev.type == T["active_ping"]).to_numpy() & silent[ev.u.to_numpy(), (ev.t.to_numpy() // DAY).astype(int)]
    w.events = ev[~lost].reset_index(drop=True)
    return w


def _benign_bursts(w, rng, b, fam_day, peak):
    """Normal behaviour that resembles an attack."""
    out = []
    n, days = w.n_users, w.days
    alive = np.arange(days)[None, :] >= w.joined_day[:, None]

    def add(t, u, name):
        out.append((np.asarray(t, float), np.full(len(t), u), np.full(len(t), T[name])))

    def at(u, day):
        return day * DAY + float(_hours(rng, peak[u], 2.5, 0.3, 1)[0]) * 3600

    def human(start, count, minutes):
        return start + np.sort(rng.uniform(0, minutes * 60, count))

    def days_with(p, who=True):
        return zip(*np.nonzero((rng.random((n, days)) < p) & alive & who))

    for f, day in zip(*np.nonzero(fam_day)):             # birthday or holiday: extra content from most members
        for u in w.families[f]:
            if w.home[u] == f and alive[u, day] and rng.random() < 0.6:
                s0 = at(u, day)
                add(human(s0, rng.integers(1, 4), 25), u, "post_create")
                add(human(s0, rng.integers(2, 12), 25), u, "comment_create")
                add(human(s0, rng.integers(3, 25), 25), u, "reaction_set")
                add(human(s0, rng.integers(2, 12), 25), u, "dm_send")
    for u, day in days_with(b["photo_dump_per_user_day"]):
        s0, m = at(u, day), rng.uniform(10, 40)
        add(human(s0, rng.integers(5, 26), m), u, "upload_finalize")
        add(human(s0, rng.integers(1, 7), m), u, "post_create")
    for u, day in days_with(b["clean_up_per_user_day"]):
        s0, m, c = at(u, day), rng.uniform(5, 20), rng.integers(5, 31)
        k = rng.binomial(c, 0.6)
        add(human(s0, k, m), u, "post_delete")
        add(human(s0, c - k, m), u, "comment_delete")
        add(human(s0, k, m), u, "upload_delete")
    browse = (rng.random((n, days)) < b["browse_per_user_day"]) & alive
    new = np.flatnonzero(w.joined_day > 0)
    browse[new, w.joined_day[new]] = True                # a new account looks around on its first day
    for u, day in zip(*np.nonzero(browse)):
        size = len(w.families[w.home[u]])
        s0, c = at(u, day), int(rng.integers(3, max(5, 2 * size)))
        add(human(s0, c, rng.uniform(5, 30)), u, "profile_view")
        add(human(s0, c, rng.uniform(5, 30)), u, "wall_view")
    for u, day in days_with(b["game_night_per_user_day"]):
        s0, h = day * DAY + rng.uniform(21.5, 23.5) * 3600, rng.uniform(1, 3.5)
        add(human(s0, int(h * rng.uniform(10, 25)), h * 60), u, "game_score_write")
        add(human(s0, int(h * 4), h * 60), u, "game_room_join")
        add(s0 + np.arange(int(np.ceil(h * 2))) * 1800, u, "active_ping")
    for u, day in days_with(b["invite_round_per_admin_day"], w.is_admin[:, None]):
        add(human(at(u, day), rng.integers(3, 13), rng.uniform(5, 30)), u, "family_invite_send")
    return out


def _targets(w, rng, t, u, ty):
    """Adds device, family, target class and target id."""
    m = len(t)
    cls = np.array([G[DEFAULT_TARGET[x]] for x in TYPES])[ty]
    f = w.home[u].copy()
    second = np.array([x[1] if len(x) > 1 else -1 for x in w.fams_of])
    use2 = (second[u] >= 0) & (rng.random(m) < 0.25)
    f[use2] = second[u][use2]
    size = np.array([len(x) for x in w.families])
    start = np.r_[0, np.cumsum(size)[:-1]]
    flat = np.concatenate(w.families)
    # people are not chosen evenly: a few favourite relatives get most visits and messages
    r = np.floor(size[f] * rng.random(m) ** 2).astype(int)
    shift = (u * 7919) % size[f]
    person = flat[start[f] + (r + shift) % size[f]]
    person = np.where(person == u, flat[start[f] + (r + shift + 1) % size[f]], person)
    tgt = np.full(m, -1, np.int64)
    is_person = np.isin(ty, [T[x] for x in PERSON_TARGET])
    tgt[is_person] = person[is_person]
    stranger = is_person & (cls == G["stranger"])
    tgt[stranger] = rng.integers(0, w.n_users, stranger.sum())
    other = cls == G["other_family"]
    tgt[other] = -2 - rng.integers(0, len(w.families), other.sum())   # families use negative ids below -1
    fam_out = np.where(np.isin(cls, [G["self"], G["system"], G["stranger"]]), -1, f)
    fam_out[other] = -2 - tgt[other]
    df = pd.DataFrame({"t": t, "u": u, "d": u * 10, "f": fam_out, "type": ty, "target": cls, "tgt": tgt,
                       "region": np.zeros(m, np.int64)})
    return df.sort_values("t", kind="stable").reset_index(drop=True)
