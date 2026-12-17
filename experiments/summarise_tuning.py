"""Writes results/tuning/SUMMARY.md and, with --freeze, the configuration of the final run (configs/FINAL_CONFIG.json)."""
import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

from experiments.tables import ci, md
from experiments.tune import OUT, SPACE, WINDOWS
from experiments.tune_select import EVEN, KIND, OWN, VARIANTS
from sim.attacks import TUNING

FINAL = "held-out and external"


def main():
    d = pd.read_csv(OUT / "scores.csv", keep_default_na=False)
    d.pr_auc = pd.to_numeric(d.pr_auc)
    a = d[(d.level == "all") & (d.family_size == "all")]
    old = pd.read_csv("results/fcad_dev_v2/scores.csv", keep_default_na=False)
    old.pr_auc = pd.to_numeric(old.pr_auc)
    old = old[(old.level == "all") & (old.family_size == "all") & (old.setting == "base")]
    trials, chosen = pd.read_csv(OUT / "trials.csv"), pd.read_csv(OUT / "chosen.csv")
    order = list(KIND) + list(VARIANTS) + [OWN, EVEN]
    s = ["# Hyper-parameter search with the same budget for every method\n",
         "Rules: `plans/TUNING_PLAN.md`, written before the search. Development period, seeds 0-2, simulator version 2. Configuration and "
         "fusion weights are chosen without the scenario they are scored on. **Development numbers, not the final result.** "
         "All trials: `trials.csv`.\n"]
    for w in WINDOWS:
        t = a[a.window == w]
        p = t.groupby(["method", "scenario"]).pr_auc.mean().unstack().loc[order]
        p["mean"] = p.mean(axis=1)
        o = old[old.window == w].groupby("method").pr_auc.mean()
        p["default settings"] = [f"{o[m]:.3f}" if m in o else "" for m in order]
        p["false alerts per 1,000 user-days"] = [f"{x:.1f}" for x in t.groupby("method").false_alerts_per_1000_user_days.mean().loc[order]]
        s += [f"\n## PR-AUC after the search, {w} windows\n", md(p, "Method")]
        m = t.groupby(["method", "seed"]).pr_auc.mean().unstack()
        q = pd.DataFrame({"FCAD minus ...": {k: ci(m.loc["FCAD"] - m.loc[k]) for k in order if k != "FCAD"}})
        s += ["\nPaired difference of the scenario mean, 95% t-interval over only 3 seeds:\n", md(q, "Method")]
        g = trials[trials.window == w].groupby("method")["mean"].agg(["count", "min", "median", "max"]).loc[list(SPACE)]
        g["count"] = g["count"].astype(str)
        s += ["\nSpread over the trials (mean PR-AUC over all six scenarios; for FCAD with the best weights of each trial). "
              "The maximum is optimistic, because it is chosen on the same scenarios:\n", md(g, "Method")]
    f = chosen[chosen.evaluated_on == FINAL]
    s += ["\n## Configuration for the held-out and external scenarios\n", "| Window | Method | Configuration | Weights self / family / population / GRU |\n|---|---|---|---|\n"
          + "".join(f"| {r.window} | {r.method} | {', '.join(f'{k} {v}' for k, v in json.loads(r.configuration).items())} | "
                    f"{'' if pd.isna(r.gru) else f'{r.self} / {r.family} / {r.population} / {r.gru}'} |\n"
                    for r in f.itertuples())]
    (OUT / "SUMMARY.md").write_text("\n".join(s), encoding="utf-8", newline="\n")
    print("\n".join(s))
    if "--freeze" in sys.argv:
        conf = dict(note="Frozen after the hyper-parameter search (plans/TUNING_PLAN.md). Used once, for seeds 100-109, weeks 7-8 and the "
                         "held-out and external scenarios. Not edited afterwards.",
                    tuning_scenarios=TUNING, windows={})
        for w in WINDOWS:
            conf["windows"][w] = {}
            for r in chosen[chosen.window == w].itertuples(index=False):
                r = r._asdict()
                c = dict(configuration=json.loads(r["configuration"]))
                weights = [r.get(k, r.get(f"_{i}")) for i, k in enumerate(("self", "family", "population", "gru"), 4)]
                if not pd.isna(weights[0]):
                    c["weights"] = dict(zip(("self", "family", "population", "gru"), map(float, weights)))
                conf["windows"][w].setdefault(r["method"], {})[r["evaluated_on"]] = c
        p = Path("configs/FINAL_CONFIG.json")
        if p.exists():
            sys.exit("configs/FINAL_CONFIG.json is frozen already.")
        p.parent.mkdir(exist_ok=True)
        p.write_text(json.dumps(conf, indent=1) + "\n", encoding="utf-8", newline="\n")
        Path("FINAL_CONFIG.sha256").write_text(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.as_posix()}\n", newline="\n")


if __name__ == "__main__":
    main()
