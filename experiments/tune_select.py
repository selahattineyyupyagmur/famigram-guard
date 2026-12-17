"""Second step of the search: chooses the configurations leave-one-scenario-out and writes results/tuning/."""
import json
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from experiments.evaluate import GRID, PARTS, metrics
from experiments.run_dev import _git
from experiments.tune import BUDGET, CACHE, DEFAULT, NET, OUT, SEEDS, SPACE, WINDOWS, configurations, path
from sim.attacks import TUNING

KIND = {"B1 static rules": "b1", "B2 Isolation Forest": "iforest", "B2 LOF": "lof", "B3 DeepLog": "deeplog", "B4 Tuor-style LSTM": "tuor"}
ALL = np.ones(len(GRID), bool)
EQUAL = np.array([0.25] * 4)
VARIANTS = {"FCAD": ("family", ALL), "FCAD without family frame": ("family", GRID[:, 1] == 0),
            "FCAD without self frame": ("family", GRID[:, 0] == 0), "FCAD without population frame": ("family", GRID[:, 2] == 0),
            "FCAD without shrinkage": ("family_noshrink", ALL), "FCAD frames only (no GRU)": ("family", GRID[:, 3] == 0)}
OWN = "FCAD without family frame, own search"
EVEN = "FCAD with equal weights"


def fast_ap(pos, normal_sorted):
    """Average precision as in scikit-learn (ties share one threshold); normal_sorted is ascending."""
    if not len(pos):
        return np.nan
    s, n = np.unique(pos, return_counts=True)
    tp = np.cumsum(n[::-1])
    fp = len(normal_sorted) - np.searchsorted(normal_sorted, s[::-1], "left")
    return float((n[::-1] * tp / (tp + fp)).sum() / len(pos))


def rows_of(seed, window):
    return pd.read_pickle(CACHE / f"rows_{seed}.pkl")[window].reset_index(drop=True)


def columns(cfg, seed, window, family="family"):
    """The four FCAD parts of every row, each divided by its 99th percentile on the recent training rows."""
    r = rows_of(seed, window)
    ref = ((r.part == "train") & r.recent).to_numpy()
    k = 0.0 if family == "family_noshrink" else cfg["pseudo"]
    x = [np.load(path(seed, window, "self", cfg["half_life"])), np.load(path(seed, window, "family", cfg["half_life"], k)),
         np.load(path(seed, window, "population")), np.load(path(seed, window, "gru", *[cfg[n] for n in NET]))]
    return r, np.stack([c / max(np.quantile(c[ref], 0.99), 1e-9) for c in x], 1).astype(float)


def aps(r, score):
    t = (r.part == "score").to_numpy()
    sc, v = r.scenario.to_numpy()[t], score[t]
    normal = np.sort(v[sc == ""])
    return [fast_ap(v[sc == s], normal) for s in TUNING]


def table(job):
    """PR-AUC per scenario: one row for a baseline, one row per weight vector for FCAD (last row = equal weights)."""
    method, cfg, seed, window, family = job
    if method in KIND:
        return np.array(aps(rows_of(seed, window), np.load(path(seed, window, KIND[method], *cfg.values()))))
    r, x = columns(cfg, seed, window, family)
    t = (r.part == "score").to_numpy()
    r, x = r[t], x[t]
    return np.array([aps(r, x @ w) for w in [*GRID, EQUAL]])


def report(job):
    method, seed, window, picks = job
    episodes = pd.read_pickle(CACHE / f"episodes_{seed}.pkl")
    out = []
    for s, (cfg, weights) in picks.items():
        if weights is None:
            r, score = rows_of(seed, window), np.load(path(seed, window, KIND[method], *cfg.values())).astype(float)
        else:
            r, x = columns(cfg, seed, window, VARIANTS.get(method, ("family",))[0])
            score = x @ np.array(weights)
        t, c = (r.part == "score").to_numpy(), (r.part == "calib").to_numpy()
        thr = np.quantile(score[c], 0.99, method="higher")
        out += metrics(r[t].reset_index(drop=True), score[t], thr, episodes, window,
                       dict(setting="base", seed=seed, window=window, method=method, scenarios=[s]))
    return out


def main(workers):
    OUT.mkdir(parents=True, exist_ok=True)
    conf = {m: configurations(m) for m in SPACE}
    fam = {"FCAD": ("family", "family_noshrink")}
    jobs = [(m, c, k, w, f) for m in SPACE for c in conf[m] for k in SEEDS for w in WINDOWS for f in fam.get(m, ("",))]
    with ProcessPoolExecutor(workers) as ex:
        res = dict(zip([(m, tuple(c.values()), k, w, f) for m, c, k, w, f in jobs], ex.map(table, jobs, chunksize=2)))

        def mean(m, w, f=""):                            # [configuration, (weights,) scenario], mean over the seeds
            return np.array([np.mean([res[m, tuple(c.values()), k, w, f] for k in SEEDS], 0) for c in conf[m]])

        picks, trials = {}, []
        for w in WINDOWS:
            tabs = {m: mean(m, w, "family" if m == "FCAD" else "") for m in SPACE}
            shrinkless = mean("FCAD", w, "family_noshrink")
            for s in [*TUNING, None]:
                use = [j for j, x in enumerate(TUNING) if x != s]
                for m in KIND:
                    i = int(tabs[m][:, use].mean(1).argmax())
                    picks.setdefault((m, w), {})[s] = (conf[m][i], None)
                grid = tabs["FCAD"][:, :-1][:, :, use].mean(2)              # [configuration, weights]
                i = int(grid.max(1).argmax())
                for name, (column, allowed) in VARIANTS.items():
                    g = grid[i] if column == "family" else shrinkless[i, :-1][:, use].mean(1)
                    picks.setdefault((name, w), {})[s] = (conf["FCAD"][i], GRID[int(np.where(allowed, g, -1).argmax())].tolist())
                g = np.where(GRID[:, 1] == 0, grid, -1)
                j, q = np.unravel_index(int(g.argmax()), g.shape)
                picks.setdefault((OWN, w), {})[s] = (conf["FCAD"][j], GRID[q].tolist())
                e = int(tabs["FCAD"][:, -1][:, use].mean(1).argmax())
                picks.setdefault((EVEN, w), {})[s] = (conf["FCAD"][e], EQUAL.tolist())
            for m in SPACE:                              # every trial is reported
                for i, c in enumerate(conf[m]):
                    v = tabs[m][i] if m in KIND else tabs[m][i, :-1]
                    q = None if m in KIND else int(v.mean(1).argmax())
                    trials.append(dict(method=m, window=w, trial=i, configuration=json.dumps(c),
                                       weights="" if q is None else json.dumps(GRID[q].tolist()),
                                       **dict(zip(TUNING, v if q is None else v[q])), mean=(v if q is None else v[q]).mean()))
        rows = [r for x in ex.map(report, [(m, k, w, {s: v for s, v in p.items() if s}) for (m, w), p in picks.items() for k in SEEDS])
                for r in x]
    pd.DataFrame(trials).to_csv(OUT / "trials.csv", index=False, float_format="%.5f", lineterminator="\n")
    pd.DataFrame(rows).to_csv(OUT / "scores.csv", index=False, float_format="%.5f", lineterminator="\n")
    pd.DataFrame([dict(method=m, window=w, evaluated_on=s or "held-out and external", configuration=json.dumps(c),
                       **dict(zip(PARTS, g or [""] * 4))) for (m, w), p in picks.items() for s, (c, g) in p.items()]
                 ).to_csv(OUT / "chosen.csv", index=False, lineterminator="\n")
    (OUT / "run.json").write_text(json.dumps(dict(
        date=time.strftime("%Y-%m-%d %H:%M:%S %z"), code_commit=_git("rev-parse", "HEAD"),
        uncommitted_code=bool(_git("status", "--porcelain", "sim", "baselines", "fcad", "experiments")),
        simulator_setting="base (version 2)", seeds=SEEDS, budget=BUDGET, configurations={m: len(c) for m, c in conf.items()},
        space=SPACE, defaults=DEFAULT), indent=1) + "\n", encoding="utf-8", newline="\n")
    d = pd.DataFrame(rows)
    d = d[(d.level == "all") & (d.family_size == "all")]
    print(d.groupby(["window", "method", "scenario"], sort=False).pr_auc.mean().unstack().assign(mean=lambda v: v.mean(axis=1))
          .round(3).to_string())
