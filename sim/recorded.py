"""Reads an exported event log (telemetry/emulator) into the table that the simulator produces, so that the same code runs on both."""
import numpy as np
import pandas as pd

from .generator import COLS, DAY
from .schema import G, T


def read(path, utc_offset_hours=3):
    """Returns (events, users, families). Pseudonyms become numbers in order of appearance; -1 = empty."""
    e = pd.read_csv(path, dtype=str, keep_default_na=False)
    local = pd.to_datetime(e.t, format="ISO8601", utc=True) + pd.Timedelta(hours=utc_offset_hours)
    day0 = local.min().normalize()
    users, fams, devices, things = ({} for _ in range(4))

    def number(col, table):
        return np.array([table.setdefault(x, len(table)) if x else -1 for x in col], dtype=np.int64)

    u = number(e.u, users)
    people = e.type.isin(["profile_view", "wall_view", "dm_send", "dm_delete", "dm_room_create", "family_invite_send",
                          "family_member_remove", "family_role_change", "block_user"]).to_numpy()
    tgt = np.full(len(e), -1, np.int64)
    tgt[people] = number(e.tgt[people], users)
    f = number(e.f, fams)
    other = (e.target == "other_family").to_numpy()
    tgt[other] = -2 - f[other]
    out = pd.DataFrame({"t": (local - day0).dt.total_seconds(), "u": u, "d": number(e.d, devices), "f": f,
                        "type": e.type.map(T), "target": e.target.map(G), "tgt": tgt, "region": 0})
    assert not out.isna().any().any(), "unknown event type or target class"
    return out[COLS].sort_values("t", kind="stable").reset_index(drop=True), users, fams
