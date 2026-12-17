"""Computes window scores of ALL methods once and caches them (cache/ is not committed). Evaluation reads the cache.

python -m experiments.scores --seeds 0 1 2 --settings base
"""
import argparse
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

CACHE = Path("cache")


def compute(job):
    setting, seed, threads, hp = job
    import torch
    torch.set_num_threads(threads)
    from baselines import deep
    from baselines.models import IForest, Lof, StaticRules
    from experiments.run_dev import TRAIN_END, WINDOWS, prepare
    from fcad import frames, sequence
    from sim.features import label_windows, usual_hours, window_features
    from sim.generator import DAY

    t0 = time.time()
    w, ev, episodes, in_score = prepare(setting, seed)
    ev = ev.reset_index(drop=True)
    train_ev = ev[ev.t < TRAIN_END * DAY]
    assert not train_ev.attack.any()
    surprise = usual_hours(train_ev, w.n_users)
    tr_stream, all_stream = sequence.Stream(train_ev, w.n_users), sequence.Stream(ev, w.n_users)
    gru = sequence.train(tr_stream, seed, hidden=hp["hidden"], lr=hp["lr"])
    g_nll, _ = sequence.surprise(gru, all_stream)
    lstm = sequence.train(tr_stream, seed, hidden=64, cell="lstm", context=False, length=32)
    _, rank = sequence.surprise(lstm, all_stream)
    log = [f"sequence models {time.time() - t0:.0f}s"]
    fam_size = np.array([len(w.families[f]) for f in w.home])
    for name, size in WINDOWS.items():
        full = window_features(ev, size, surprise)
        is_train = full.win.to_numpy() < TRAIN_END * DAY // size
        tab = label_windows(full, episodes, size)
        calib = ~is_train & ~in_score[full.u.to_numpy()]
        out = tab[["u", "win", "scenario", "level"]].copy()
        out["part"] = np.where(is_train, "train", np.where(calib, "calib", "score"))
        out["family_size"] = fam_size[out.u.to_numpy()]
        out["recent"] = full.win.to_numpy() >= 14 * DAY // size
        for key, m in (("b1", StaticRules()), ("iforest", IForest()), ("lof", Lof())):
            m.fit(full[is_train], full[calib], seed)
            v = np.zeros(len(full))
            v[~is_train] = m.score(full[~is_train])
            out[key] = v
        out["deeplog"] = sequence.per_window(full, all_stream, (rank >= hp["top_g"]).astype(float), size, "sum")
        out["tuor"] = deep.score(full, size, TRAIN_END, seed)
        out["gru"] = sequence.per_window(full, all_stream, g_nll, size, "top5")
        z = frames.deviations(full, w.home, w.families, size, TRAIN_END, hp["half_life"], hp["pseudo"])
        z0 = frames.deviations(full, w.home, w.families, size, TRAIN_END, hp["half_life"], 0.0)
        for k in z:
            out[k] = frames.top3(z[k])
        out["family_noshrink"] = frames.top3(z0["family"])
        CACHE.mkdir(exist_ok=True)
        out.to_pickle(CACHE / f"{setting}_{seed}_{name}.pkl")
        np.savez_compressed(CACHE / f"{setting}_{seed}_{name}_z.npz", **{k: v[~is_train].astype("f4") for k, v in z.items()})
        log.append(f"{name} {time.time() - t0:.0f}s")
    pd.to_pickle([(e.scenario, e.level, e.user, e.intervals) for e in episodes], CACHE / f"{setting}_{seed}_episodes.pkl")
    return f"{setting} seed {seed}: " + ", ".join(log)


DEFAULT = dict(hidden=32, lr=1e-3, half_life=7.0, pseudo=5.0, top_g=9)

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    p.add_argument("--settings", nargs="+", default=["base"])
    p.add_argument("--workers", type=int, default=3)
    p.add_argument("--threads", type=int, default=4)
    a = p.parse_args()
    if any(s >= 100 for s in a.seeds):
        sys.exit("Seeds 100-109 are reserved for the final run after the configuration freeze (C3).")
    with ProcessPoolExecutor(a.workers) as ex:
        for line in ex.map(compute, [(s, k, a.threads, DEFAULT) for s in a.settings for k in a.seeds]):
            print(line, flush=True)
