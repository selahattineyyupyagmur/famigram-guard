"""Development run on weeks 5-6 (plans/C1_PLAN.md). Weeks 7-8 and the held-out scenarios are never scored here.

python -m experiments.run_dev --seeds 0 --methods b1 --out results/first_number
python -m experiments.run_dev --seeds 0 1 2 --settings all --reads both --out results/dev
"""
import argparse
import json
import platform
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.metrics import average_precision_score, roc_auc_score

from baselines.models import IForest, Lof, StaticRules
from sim import config
from sim.attacks import LEVELS, TUNING, inject
from sim.features import label_windows, usual_hours, window_features, without_reads
from sim.generator import DAY, simulate
from sim.schema import T

TRAIN_END, DEV_END = 28, 42                              # days; 42-56 reserved for the final evaluation (C3)
WINDOWS = {"1h": 3600, "24h": DAY}
METHODS = {"b1": StaticRules, "iforest": IForest, "lof": Lof}
PER_CELL = 2                                             # episodes per scenario and intensity


def prepare(setting, seed):
    w = simulate(config.load(setting), seed)
    fams = np.random.default_rng([seed, 4]).permutation(len(w.families))
    scored = np.zeros(len(w.families), bool)
    scored[fams[: len(fams) // 2]] = True
    in_score = scored[w.home]
    ev, episodes = inject(w, TUNING, np.flatnonzero(in_score), TRAIN_END, DEV_END - 1, PER_CELL, seed)
    if w.cfg["derived"]["users_without_heartbeat"] >= 1:  # setting no_heartbeats: attackers do not send any either
        ev = ev[ev.type != T["active_ping"]]
    return w, ev[ev.t < DEV_END * DAY], episodes, in_score


def evaluate(setting, seed, methods, reads=("all",)):
    t0 = time.time()
    w, ev, episodes, in_score = prepare(setting, seed)
    train_ev, dev_ev = ev[ev.t < TRAIN_END * DAY], ev[ev.t >= TRAIN_END * DAY]
    assert not train_ev.attack.any()
    rows = []
    for mode in reads:
        a, b = (train_ev, dev_ev) if mode == "all" else (without_reads(train_ev), without_reads(dev_ev))
        surprise = usual_hours(a, w.n_users)
        for wn, size in WINDOWS.items():
            train = window_features(a, size, surprise)
            tab = label_windows(window_features(b, size, surprise), episodes, size)
            s = in_score[tab.u.to_numpy()]
            calib, test = tab[~s], tab[s].reset_index(drop=True)
            assert (calib.scenario == "").all()
            normal = (test.scenario == "").to_numpy()
            user_days = len(np.unique(np.c_[test.u[normal], (test.win[normal] * size) // DAY], axis=0))
            for key in methods:
                m = METHODS[key]().fit(train, calib, seed)
                sc = m.score(test)
                thr = np.quantile(m.score(calib), 0.99, method="higher")
                alarm = sc > thr
                base = dict(setting=setting, seed=seed, reads=mode, window=wn, method=m.name)
                false = dict(fpr=alarm[normal].mean(),
                             false_alerts_per_1000_user_days=alarm[normal].sum() / user_days * 1000)
                for sid in TUNING:
                    for lv in ["all"] + LEVELS:
                        pos = ((test.scenario == sid) & ((lv == "all") | (test.level == lv))).to_numpy()
                        use = normal | pos
                        # an episode is found if at least one of its windows raises an alarm
                        found = [bool(alarm[(test.u == e.user).to_numpy() & pos].any())
                                 for e in episodes if e.scenario == sid and lv in ("all", e.level)]
                        n = int(pos.sum())
                        rows.append(dict(
                            base, scenario=sid, level=lv, positives=n, normals=int(normal.sum()), chance=n / use.sum(),
                            pr_auc=average_precision_score(pos[use], sc[use]) if n else np.nan,
                            roc_auc=roc_auc_score(pos[use], sc[use]) if n else np.nan,
                            recall_at_1pct=alarm[pos].mean() if n else np.nan,
                            episodes=len(found), episodes_found=sum(found), **false))
    norm = ev[~ev.attack]
    user_days = int((DEV_END - np.minimum(w.joined_day, DEV_END)).sum())
    info = dict(setting=setting, seed=seed, users=w.n_users, families=len(w.families), normal_events=len(norm),
                user_days=user_days, seconds=round(time.time() - t0, 1),
                reads_per_user_day=round(norm.type.isin([T[x] for x in ("profile_view", "wall_view", "family_view",
                                                                        "search_query")]).sum() / user_days, 2))
    for k in ("post_create", "comment_create", "story_create", "dm_send"):
        info[f"{k}_per_user_day"] = round(int((norm.type == T[k]).sum()) / user_days, 2)
    return rows, info


def _job(a):
    return evaluate(*a)


def _git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True).stdout.strip()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--seeds", type=int, nargs="+", default=[0])
    p.add_argument("--settings", nargs="+", default=["base"])
    p.add_argument("--methods", nargs="+", default=list(METHODS))
    p.add_argument("--reads", choices=["all", "both"], default="all")
    p.add_argument("--out", required=True)
    p.add_argument("--workers", type=int, default=6)
    a = p.parse_args()
    if any(s >= 100 for s in a.seeds):
        sys.exit("Seeds 100-109 are reserved for the final run after the configuration freeze (C3).")
    st = config.settings() if a.settings == ["all"] else a.settings
    reads = ("all", "none") if a.reads == "both" else ("all",)
    jobs = [(s, k, a.methods, reads if s == "base" else ("all",)) for s in st for k in a.seeds]
    with ProcessPoolExecutor(min(a.workers, len(jobs))) as ex:
        res = list(ex.map(_job, jobs))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame([r for rows, _ in res for r in rows])
    df.to_csv(out / "scores.csv", index=False, float_format="%.5f", lineterminator="\n")
    pd.DataFrame([i for _, i in res]).to_csv(out / "simulated_population.csv", index=False, lineterminator="\n")
    (out / "run.json").write_text(json.dumps(dict(
        date=time.strftime("%Y-%m-%d %H:%M:%S %z"), code_commit=_git("rev-parse", "HEAD"),
        uncommitted_code=bool(_git("status", "--porcelain", "sim", "baselines", "experiments")),
        command=sys.argv[1:], python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__,
        sklearn=sklearn.__version__), indent=1) + "\n", encoding="utf-8", newline="\n")
    d = df[df.level == "all"].groupby(["reads", "setting", "window", "method", "scenario"], sort=False)
    print(d.pr_auc.mean().unstack().assign(mean=lambda x: x.mean(axis=1)).round(3).to_string())


if __name__ == "__main__":
    main()
