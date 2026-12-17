"""User-window features. The same table is given to every method (fair comparison, proposal Section 9)."""
import numpy as np
import pandas as pd

from .generator import DAY
from .schema import READ_IDS, T, TYPES

N = len(TYPES)
COUNT_COLS = [f"n_{x}" for x in TYPES]
GROUPS = {
    "g_content": ["post_create", "post_edit", "story_create", "comment_create", "reaction_set"],
    "g_delete": ["post_delete", "story_delete", "comment_delete", "dm_delete", "upload_delete"],
    "g_messages": ["dm_send", "dm_room_create"],
    "g_reads": ["profile_view", "wall_view", "family_view", "search_query"],
    "g_family": ["family_join_request", "family_invite_send", "family_member_remove", "family_role_change",
                 "family_settings_change"],
    "g_games": ["game_score_write", "game_room_create", "game_room_join"],
    "g_uploads": ["upload_finalize"],
    "g_pings": ["active_ping"],
    "g_device": ["session_start", "device_new", "signin_region_change"],
}
FAMILIES = {                                             # feature families of the scenario template
    "volume_rates": ["n_events", "g_content", "g_delete", "g_messages", "g_reads", "g_family", "g_games", "g_uploads",
                     "g_pings"],
    "inter_event_timing": ["gap_median", "gap_cv"],
    "fan_out": ["distinct_people", "distinct_families"],
    "read_write_ratio": ["read_write"],
    "off_hours_share": ["night_share", "unusual_hour"],
    "device_change": ["g_device"],
    "sequence": ["entropy"],                             # real sequence models (B3, B4, FCAD) come in C2
}
FEATURES = [x for v in FAMILIES.values() for x in v]


def usual_hours(events, n_users):
    """-log share of events per user and hour in the training weeks, smoothed with the population."""
    h = np.zeros((n_users, 24))
    np.add.at(h, (events.u.to_numpy(), ((events.t % DAY) // 3600).astype(int).to_numpy()), 1)
    pop = h.sum(0) / h.sum()
    p = (h + 20 * pop) / (h.sum(1, keepdims=True) + 20)
    return -np.log(p)


def window_features(ev, window, hour_surprise):
    """One row per (user, window) that contains at least one event."""
    ev = ev.sort_values(["u", "t"], kind="stable")
    u, t, ty = ev.u.to_numpy(), ev.t.to_numpy(), ev.type.to_numpy()
    win = np.floor(t / window).astype(np.int64)
    new = np.r_[True, (u[1:] != u[:-1]) | (win[1:] != win[:-1])]
    g = np.cumsum(new) - 1
    m = g[-1] + 1
    cnt = np.zeros((m, N))
    np.add.at(cnt, (g, ty), 1)
    tot = cnt.sum(1)
    out = {"u": u[new], "win": win[new], "n_events": tot}
    for i, c in enumerate(COUNT_COLS):
        out[c] = cnt[:, i]
    for name, members in GROUPS.items():
        out[name] = cnt[:, [T[x] for x in members]].sum(1)

    gap = np.diff(t, prepend=t[0])
    inner = ~new
    gi, gv = g[inner], gap[inner]
    k = np.bincount(gi, minlength=m)
    mean = np.bincount(gi, gv, m) / np.maximum(k, 1)
    sq = np.bincount(gi, gv ** 2, m) / np.maximum(k, 1)
    cv = np.sqrt(np.maximum(sq - mean ** 2, 0)) / np.maximum(mean, 1e-9)
    med = pd.Series(np.log1p(gv)).groupby(gi).median().reindex(range(m)).to_numpy()
    few = k < 3                                          # too few gaps to say anything: filled with the training median
    out["gap_median"] = np.where(few, np.nan, med)
    out["gap_cv"] = np.where(few, np.nan, cv)

    def distinct(col, valid):
        x = np.unique(np.c_[g[valid], col[valid]], axis=0)
        return np.bincount(x[:, 0], minlength=m).astype(float)

    tgt, fam = ev.tgt.to_numpy(), ev.f.to_numpy()
    out["distinct_people"] = distinct(tgt, tgt >= 0)
    out["distinct_families"] = distinct(fam, fam >= 0)
    writes = tot - out["g_reads"] - out["g_pings"] - out["g_device"]
    out["read_write"] = np.log((out["g_reads"] + 1) / (writes + 1))
    hour = ((t % DAY) // 3600).astype(int)
    out["night_share"] = np.bincount(g, hour < 6, m) / tot
    out["unusual_hour"] = np.bincount(g, hour_surprise[u, hour], m) / tot
    p = cnt / tot[:, None]
    out["entropy"] = -(p * np.log(np.where(p > 0, p, 1))).sum(1)
    return pd.DataFrame(out)


def without_reads(ev):
    """The event log as it would be if read events were not collected."""
    return ev[~ev.type.isin(READ_IDS)]


def label_windows(tab, episodes, window):
    """Adds scenario and level. Positive = the actor's window overlaps an active interval of the episode."""
    sc = np.full(len(tab), "", dtype=object)
    lv = np.full(len(tab), "", dtype=object)
    key = {(a, b): i for i, (a, b) in enumerate(zip(tab.u.to_numpy(), tab.win.to_numpy()))}
    for e in episodes:
        for a, b in e.intervals:
            for x in range(int(a // window), int(np.nextafter(b, a) // window) + 1):
                i = key.get((e.user, x))
                if i is not None:
                    sc[i], lv[i] = e.scenario, e.level
    return tab.assign(scenario=sc, level=lv)
