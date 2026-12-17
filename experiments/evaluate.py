"""Evaluates cached scores (experiments/scores.py) of all methods on the development period.

The fusion weights of FCAD are chosen leave-one-scenario-out: for scenario s only the other five tuning scenarios are used.
python -m experiments.evaluate --settings base --seeds 0 1 2 --out results/fcad_dev
"""
import argparse
import itertools
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import yaml
from sklearn.metrics import average_precision_score

from experiments.run_dev import _git
from experiments.scores import CACHE, DEFAULT
from sim.attacks import LEVELS, TUNING
from sim.features import FAMILIES, FEATURES
from sim.generator import DAY

WINDOWS = {"1h": 3600, "24h": DAY}
BASELINES = {"b1": "B1 static rules", "iforest": "B2 Isolation Forest", "lof": "B2 LOF", "deeplog": "B3 DeepLog",
             "tuor": "B4 Tuor-style LSTM"}
PARTS = ["self", "family", "population", "gru"]
GRID = np.array([g for g in itertools.product(range(11), repeat=4) if sum(g) == 10]) / 10
VARIANTS = {                                             # name -> (family column, allowed weights)
    "FCAD": ("family", np.ones(len(GRID), bool)),
    "FCAD without family frame": ("family", GRID[:, 1] == 0),
    "FCAD without self frame": ("family", GRID[:, 0] == 0),
    "FCAD without population frame": ("family", GRID[:, 2] == 0),
    "FCAD without shrinkage": ("family_noshrink", np.ones(len(GRID), bool)),
    "FCAD frames only (no GRU)": ("family", GRID[:, 3] == 0),
}
SIZES = {"2-4": (2, 4), "5-10": (5, 10), "11-30": (11, 99)}
FEATURE_FAMILY = {f: k for k, v in FAMILIES.items() for f in v}


def load(setting, seed, window):
    d = pd.read_pickle(CACHE / f"{setting}_{seed}_{window}.pkl").reset_index(drop=True)
    ref = d[(d.part == "train") & d.recent]
    scale = {}
    for c in ["self", "family", "family_noshrink", "population", "gru"]:
        scale[c] = max(ref[c].quantile(0.99), 1e-9)
        d[c] = d[c] / scale[c]
    return d, scale


def parts(d, fam):
    return d[["self", fam, "population", "gru"]].to_numpy()


def ap_grid(job):
    """PR-AUC of every weight vector for every tuning scenario: array [grid, scenario], per family column."""
    setting, seed, window = job
    d, _ = load(setting, seed, window)
    t = d[d.part == "score"]
    normal = (t.scenario == "").to_numpy()
    out = {}
    for fam in ("family", "family_noshrink"):
        x = parts(t, fam)
        a = np.zeros((len(GRID), len(TUNING)))
        for j, s in enumerate(TUNING):
            use = normal | (t.scenario == s).to_numpy()
            y, xs = (t.scenario == s).to_numpy()[use], x[use]
            for i, w in enumerate(GRID):
                a[i, j] = average_precision_score(y, xs @ w)
        out[fam] = a
    return job, out


def best(table, allowed, left_out=None):
    """Weights with the highest mean PR-AUC over the scenarios that are not left out."""
    cols = [j for j, s in enumerate(TUNING) if s != left_out]
    m = np.where(allowed, table[:, cols].mean(1), -1)
    return GRID[int(m.argmax())]


def metrics(t, score, thr, episodes, window, base):
    normal = (t.scenario == "").to_numpy()
    alarm = score > thr
    size = WINDOWS[window]
    user_days = len(np.unique(np.c_[t.u[normal], (t.win[normal] * size) // DAY], axis=0))
    rows = []
    for s in base.pop("scenarios"):
        for lv in ["all"] + LEVELS:
            for fs in (["all"] + list(SIZES) if lv == "all" else ["all"]):
                inside = np.ones(len(t), bool) if fs == "all" else t.family_size.between(*SIZES[fs]).to_numpy()
                pos = ((t.scenario == s) & ((lv == "all") | (t.level == lv))).to_numpy() & inside
                use = (normal & inside) | pos
                found = [bool(alarm[(t.u == u).to_numpy() & pos].any()) for sc, el, u, _ in episodes
                         if sc == s and lv in ("all", el) and (pos & (t.u == u).to_numpy()).any()]
                rows.append(dict(base, scenario=s, level=lv, family_size=fs, positives=int(pos.sum()),
                                 chance=pos.sum() / use.sum(),
                                 pr_auc=average_precision_score(pos[use], score[use]) if pos.any() else np.nan,
                                 recall_at_1pct=alarm[pos].mean() if pos.any() else np.nan,
                                 episodes=len(found), episodes_found=sum(found),
                                 false_alerts_per_1000_user_days=alarm[normal].sum() / user_days * 1000))
    return rows


def final(job):
    setting, seed, window, weights = job
    d, scale = load(setting, seed, window)
    t, calib = d[d.part == "score"], d[d.part == "calib"]
    episodes = pd.read_pickle(CACHE / f"{setting}_{seed}_episodes.pkl")
    base = dict(setting=setting, seed=seed, window=window)
    rows = []
    for k, name in BASELINES.items():
        thr = np.quantile(calib[k], 0.99, method="higher")
        rows += metrics(t, t[k].to_numpy(), thr, episodes, window, dict(base, method=name, scenarios=TUNING))
    z = np.load(CACHE / f"{setting}_{seed}_{window}_z.npz")
    late = d[d.part != "train"].index
    expl = []
    for name, (fam, _) in VARIANTS.items():
        for s in TUNING:
            w = weights[name, s]
            c, score = parts(calib, fam) @ w, parts(t, fam) @ w
            thr = np.quantile(c, 0.99, method="higher")
            rows += metrics(t, score, thr, episodes, window, dict(base, method=name, scenarios=[s]))
            if name != "FCAD":
                continue
            named = set(yaml.safe_load(next(Path("scenarios").glob(f"{s}_*.yaml")).read_text(encoding="utf-8"))
                        ["expected_feature_families"])
            hit = ((t.scenario == s).to_numpy() & (score > thr))
            r = late.get_indexer(t.index[hit])
            part = sum(w[i] * z[k][r] / scale[k] for i, k in enumerate(("self", "family", "population")))
            for row in np.argsort(-part, axis=1)[:, :3]:
                got = [FEATURE_FAMILY[FEATURES[i]] in named for i in row]
                expl.append(dict(base, scenario=s, first_in=got[0], all_in=all(got), any_in=any(got),
                                 top=" | ".join(FEATURES[i] for i in row)))
    return rows, expl


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--settings", nargs="+", default=["base"])
    p.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    p.add_argument("--out", required=True)
    p.add_argument("--workers", type=int, default=12)
    a = p.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    jobs = [(s, k, w) for s in a.settings for k in a.seeds for w in WINDOWS]
    with ProcessPoolExecutor(a.workers) as ex:
        grids = dict(ex.map(ap_grid, jobs))
        chosen, final_jobs = [], []
        for s, w in itertools.product(a.settings, WINDOWS):
            weights = {}
            for name, (fam, allowed) in VARIANTS.items():
                table = np.mean([grids[s, k, w][fam] for k in a.seeds], axis=0)
                for sid in TUNING + [None]:
                    weights[name, sid] = best(table, allowed, sid)
                    chosen.append(dict(setting=s, window=w, method=name, evaluated_on=sid or "held-out and external",
                                       **dict(zip(PARTS, weights[name, sid]))))
            final_jobs += [(s, k, w, weights) for k in a.seeds]
        res = list(ex.map(final, final_jobs))
    df = pd.DataFrame([r for x, _ in res for r in x])
    df.to_csv(out / "scores.csv", index=False, float_format="%.5f", lineterminator="\n")
    pd.DataFrame([r for _, x in res for r in x]).to_csv(out / "explanations.csv", index=False, lineterminator="\n")
    pd.DataFrame(chosen).to_csv(out / "fusion_weights.csv", index=False, lineterminator="\n")
    (out / "run.json").write_text(json.dumps(dict(
        date=time.strftime("%Y-%m-%d %H:%M:%S %z"), code_commit=_git("rev-parse", "HEAD"),
        uncommitted_code=bool(_git("status", "--porcelain", "sim", "baselines", "fcad", "experiments")),
        settings=a.settings, seeds=a.seeds, hyperparameters=DEFAULT), indent=1) + "\n", encoding="utf-8", newline="\n")
    x = df[(df.level == "all") & (df.family_size == "all")]
    print(x.groupby(["setting", "window", "method", "scenario"], sort=False).pr_auc.mean().unstack()
          .assign(mean=lambda v: v.mean(axis=1)).round(3).to_string())


if __name__ == "__main__":
    main()
