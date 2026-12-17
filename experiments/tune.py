"""Hyper-parameter search with the same budget for every method. Rules: plans/TUNING_PLAN.md (written before this file).

python -m experiments.tune compute            # about 40 minutes with 11 workers; can be stopped and started again
python -m experiments.tune select             # about one minute; writes results/tuning/
"""
import argparse
import itertools
import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd

from sim.attacks import TUNING
from sim.generator import DAY

CACHE, OUT = Path("cache/tune"), Path("results/tuning")
WINDOWS = {"1h": 3600, "24h": DAY}
SEEDS, BUDGET = (0, 1, 2), 30
SPACE = {
    "B1 static rules": dict(percentile=[90, 95, 97.5, 99, 99.5, 99.9]),
    "B2 Isolation Forest": dict(trees=[100, 300], rows=[256, 1024, 4096], features=[0.5, 1.0]),
    "B2 LOF": dict(k=[5, 10, 20, 35, 50, 100]),
    "B3 DeepLog": dict(hidden=[32, 64, 128], layers=[1, 2], lr=[1e-3, 3e-3, 3e-4], length=[16, 32, 64], top_g=[3, 5, 9, 15]),
    "B4 Tuor-style LSTM": dict(hidden=[32, 64, 128], lr=[1e-3, 3e-3, 1e-2], epochs=[6, 12, 24], batch=[64, 128]),
    "FCAD": dict(hidden=[32, 64, 128], layers=[1, 2], lr=[1e-3, 3e-3, 3e-4], length=[32, 64, 128],
                 half_life=[3.0, 7.0, 14.0], pseudo=[2.0, 5.0, 10.0, 20.0]),
}
DEFAULT = {
    "B1 static rules": dict(percentile=99.5), "B2 Isolation Forest": dict(trees=100, rows=256, features=1.0), "B2 LOF": dict(k=20),
    "B3 DeepLog": dict(hidden=64, layers=1, lr=1e-3, length=32, top_g=9),
    "B4 Tuor-style LSTM": dict(hidden=64, lr=3e-3, epochs=12, batch=64),
    "FCAD": dict(hidden=32, layers=1, lr=1e-3, length=64, half_life=7.0, pseudo=5.0),
}
NET = ("hidden", "layers", "lr", "length")


def configurations(method):
    """The drawn configurations in drawing order (all of them if the space has at most BUDGET)."""
    keys = list(SPACE[method])
    every = [dict(zip(keys, v)) for v in itertools.product(*SPACE[method].values())]
    if len(every) <= BUDGET:
        return every
    rng = np.random.default_rng([2027, list(SPACE).index(method)])
    return [every[i] for i in rng.choice(len(every), BUDGET, replace=False)]


def tag(*values):
    return "_".join(str(v) for v in values)


def path(seed, window, kind, *values):
    return CACHE / f"{seed}_{window}_{kind}_{tag(*values)}.npy"


def units():
    """Every separate piece of work: (kind, parameters, seed). Shared trained models appear once."""
    out = []
    for seed in SEEDS:
        for kind, method in (("deeplog", "B3 DeepLog"), ("gru", "FCAD")):
            for net in dict.fromkeys(tuple(c[k] for k in NET) for c in configurations(method)):
                out.append((kind, net, seed))
        out += [("tuor", tuple(c.values()), seed) for c in configurations("B4 Tuor-style LSTM")]
        out += [("iforest", tuple(c.values()), seed) for c in configurations("B2 Isolation Forest")]
        out += [("lof", tuple(c.values()), seed) for c in configurations("B2 LOF")]
        out += [("b1", tuple(c.values()), seed) for c in configurations("B1 static rules")]
        hl = dict.fromkeys((c["half_life"], c["pseudo"]) for c in configurations("FCAD"))
        out += [("frames", x, seed) for x in hl] + [("frames", (h, 0.0), seed) for h in dict.fromkeys(h for h, _ in hl)]
    # long jobs first, so that no worker is left with one at the end
    cost = {"deeplog": 4, "gru": 4, "tuor": 3, "frames": 1, "iforest": 1, "lof": 1, "b1": 0}
    return sorted(out, key=lambda x: (-cost[x[0]], -x[1][0] * x[1][1] if x[0] in ("deeplog", "gru") else 0))


def prepare_seed(seed):
    """Events, features and labels of one seed, saved once."""
    from experiments.run_dev import TRAIN_END, prepare
    from sim.features import label_windows, usual_hours, window_features
    f = CACHE / f"data_{seed}.pkl"
    if f.exists():
        return
    w, ev, episodes, in_score = prepare("base", seed)
    ev = ev.reset_index(drop=True)
    surprise = usual_hours(ev[ev.t < TRAIN_END * DAY], w.n_users)
    size_of = np.array([len(w.families[f]) for f in w.home])
    tabs, rows = {}, {}
    for name, size in WINDOWS.items():
        full = window_features(ev, size, surprise)
        is_train = full.win.to_numpy() < TRAIN_END * DAY // size
        r = label_windows(full, episodes, size)[["u", "win", "scenario", "level"]].copy()
        r["part"] = np.where(is_train, "train", np.where(in_score[full.u.to_numpy()], "score", "calib"))
        r["family_size"] = size_of[r.u.to_numpy()]
        r["recent"] = full.win.to_numpy() >= 14 * DAY // size
        tabs[name], rows[name] = full, r
    pd.to_pickle([(e.scenario, e.level, e.user, e.intervals) for e in episodes], CACHE / f"episodes_{seed}.pkl")
    pd.to_pickle(rows, CACHE / f"rows_{seed}.pkl")
    pd.to_pickle(dict(ev=ev, tabs=tabs, home=w.home, families=w.families, n_users=w.n_users), f)


_data = {}


def work(unit):
    kind, par, seed = unit
    t0 = time.time()
    import torch
    torch.set_num_threads(1)
    from baselines import deep
    from baselines.models import IForest, Lof, StaticRules
    from experiments.run_dev import TRAIN_END
    from fcad import frames, sequence
    if seed not in _data:
        _data.clear()                                    # one seed at a time keeps the memory small
        _data[seed] = pd.read_pickle(CACHE / f"data_{seed}.pkl"), pd.read_pickle(CACHE / f"rows_{seed}.pkl")
    d, rows = _data[seed]

    def save(window, name, values, *p):
        v = np.asarray(values, "f4")
        assert np.isfinite(v).all(), (unit, window)
        np.save(path(seed, window, name, *p), v)

    if kind in ("deeplog", "gru"):
        hidden, layers, lr, length = par
        if "streams" not in d:
            ev = d["ev"]
            d["streams"] = (sequence.Stream(ev[ev.t < TRAIN_END * DAY], d["n_users"]), sequence.Stream(ev, d["n_users"]))
        tr, every = d["streams"]
        m = sequence.train(tr, seed, hidden=hidden, layers=layers, lr=lr, length=length,
                           **(dict(cell="lstm", context=False) if kind == "deeplog" else {}))
        nll, rank = sequence.surprise(m, every)
        for wn, size in WINDOWS.items():
            if kind == "gru":
                save(wn, "gru", sequence.per_window(d["tabs"][wn], every, nll, size, "top5"), *par)
            else:
                for g in SPACE["B3 DeepLog"]["top_g"]:
                    save(wn, "deeplog", sequence.per_window(d["tabs"][wn], every, (rank >= g).astype(float), size, "sum"), *par, g)
    for wn, size in WINDOWS.items():
        full, part = d["tabs"][wn], rows[wn].part.to_numpy()
        if kind == "tuor":
            hidden, lr, epochs, batch = par
            save(wn, "tuor", deep.score(full, size, TRAIN_END, seed, hidden, lr, epochs, batch), *par)
        elif kind in ("b1", "iforest", "lof"):
            m = {"b1": StaticRules, "iforest": IForest, "lof": Lof}[kind](*par)
            m.fit(full[part == "train"], full[part == "calib"], seed)
            v = np.zeros(len(full))
            v[part != "train"] = m.score(full[part != "train"])
            save(wn, kind, v, *par)
        elif kind == "frames":
            z = frames.deviations(full, d["home"], d["families"], size, TRAIN_END, *par)
            save(wn, "family", frames.top3(z["family"]), *par)
            save(wn, "self", frames.top3(z["self"]), par[0])
            save(wn, "population", frames.top3(z["population"]))
    (CACHE / f"done_{kind}_{tag(*par)}_{seed}").write_text(f"{time.time() - t0:.1f}")
    return unit, time.time() - t0


def _low_priority():
    if os.name == "nt":
        import ctypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()), 0x4000)      # below normal


def compute(workers):
    CACHE.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(3) as ex:
        list(ex.map(prepare_seed, SEEDS))
    todo = [x for x in units() if not (CACHE / f"done_{x[0]}_{tag(*x[1])}_{x[2]}").exists()]
    print(len(units()), "units,", len(todo), "to do", flush=True)
    t0 = time.time()
    with ProcessPoolExecutor(workers, initializer=_low_priority) as ex:
        for i, f in enumerate(as_completed([ex.submit(work, x) for x in todo]), 1):
            (kind, par, seed), s = f.result()
            if i % 20 == 0 or i == len(todo):
                print(f"{i}/{len(todo)} after {(time.time() - t0) / 60:.1f} min; last: {kind} {par} seed {seed} {s:.0f}s", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("step", choices=["compute", "select"])
    p.add_argument("--workers", type=int, default=11)
    a = p.parse_args()
    if a.step == "compute":
        compute(a.workers)
    else:
        from experiments.tune_select import main
        main(a.workers)
