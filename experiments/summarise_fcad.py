"""Writes results/fcad_dev/SUMMARY.md and components.csv. Run: python -m experiments.summarise_fcad"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

from experiments.evaluate import BASELINES, VARIANTS, WINDOWS, load
from sim.attacks import TUNING

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "results/fcad_dev")
T3 = 4.303                                               # Student t, 2 degrees of freedom, 95%


def md(df, index, fmt="{:.3f}"):
    head = "| " + " | ".join([index] + [str(c) for c in df.columns]) + " |\n" + "|---" * (len(df.columns) + 1) + "|\n"
    return head + "".join("| " + " | ".join([str(i)] + [x if isinstance(x, str) else fmt.format(x) for x in r]) + " |\n"
                          for i, r in zip(df.index, df.to_numpy()))


def ci(x):
    x = np.asarray(x, float)
    return f"{x.mean():+.3f} [{x.mean() - T3 * x.std(ddof=1) / 3 ** .5:+.3f}, {x.mean() + T3 * x.std(ddof=1) / 3 ** .5:+.3f}]"


d = pd.read_csv(OUT / "scores.csv", keep_default_na=False)
for c in ["pr_auc", "recall_at_1pct", "chance"]:
    d[c] = pd.to_numeric(d[c])
all_ = d[(d.level == "all") & (d.family_size == "all")]
base = all_[all_.setting == "base"]
methods = list(BASELINES.values()) + list(VARIANTS)
s = ["# Development results of all methods (weeks 5-6, seeds 0, 1, 2)\n",
     "**Development numbers only**: default hyper-parameters, tuning scenarios only, not evidence for RQ1-RQ3. Fusion weights "
     "are chosen leave-one-scenario-out, averaged over the three seeds. `run.json` names the code commit.\n"]
comp = []
for w in WINDOWS:
    t = base[base.window == w]
    p = t.groupby(["method", "scenario"]).pr_auc.mean().unstack().loc[methods]
    p["mean"] = p.mean(axis=1)
    s += [f"\n## PR-AUC, {w} windows, base setting\n", md(p, "Method")]
    m = t.groupby(["method", "seed"]).pr_auc.mean().unstack()
    q = pd.DataFrame({"FCAD minus ...": {k: ci(m.loc["FCAD"] - m.loc[k]) for k in methods if k != "FCAD"}})
    s += ["\nPaired difference of the scenario mean, 95% t-interval over only 3 seeds (wide by construction):\n", md(q, "Method")]
    e = d[(d.setting == "base") & (d.window == w) & (d.level != "all")].groupby(["method", "level"])[
        ["episodes_found", "episodes"]].sum()
    g = (e.episodes_found.astype(str) + " / " + e.episodes.astype(str)).unstack()[["low", "medium", "high"]].loc[methods]
    g["false alerts per 1,000 user-days"] = [f"{x:.1f}" for x in t.groupby("method").false_alerts_per_1000_user_days
                                             .mean().loc[methods]]
    s += [f"\nEpisodes found at the 1% threshold, {w}:\n", md(g, "Method")]
    f = d[(d.setting == "base") & (d.window == w) & (d.family_size != "all")]
    g = f.groupby(["method", "family_size"]).pr_auc.mean().unstack()[["2-4", "5-10", "11-30"]].loc[
        ["FCAD", "FCAD without family frame", "FCAD without shrinkage"]]
    n = f[f.method == "FCAD"].groupby("family_size").episodes.sum()
    s += [f"\nBy family size, {w} (episodes: " + ", ".join(f"{k}: {n[k]}" for k in g.columns) + "):\n", md(g, "Method")]
    for k in range(3):                                   # every component alone
        x, _ = load("base", k, w)
        x = x[x.part == "score"]
        ok = (x.scenario == "").to_numpy()
        for c in ["self", "family", "family_noshrink", "population", "gru"]:
            for sid in TUNING:
                y = (x.scenario == sid).to_numpy()
                comp.append(dict(window=w, seed=k, component=c, scenario=sid, pr_auc=average_precision_score(
                    y[ok | y], x[c].to_numpy()[ok | y])))
    c = pd.DataFrame(comp)
    c = c[c.window == w].groupby(["component", "scenario"]).pr_auc.mean().unstack()
    c["mean"] = c.mean(axis=1)
    s += [f"\nEach component of FCAD alone, {w}:\n", md(c, "Component")]
pd.DataFrame(comp).to_csv(OUT / "components.csv", index=False, float_format="%.5f", lineterminator="\n")
x = pd.read_csv(OUT / "explanations.csv")
x = x[x.setting == "base"]
g = x.groupby(["window", "scenario"])[["first_in", "any_in", "all_in"]].mean()
g.insert(0, "alerts", x.groupby(["window", "scenario"]).size().astype(str))
g.index = [f"{a}, {b}" for a, b in g.index]
s += ["\n## Explanations: share of correct alerts whose top features belong to the families named in the frozen scenario\n",
      md(g, "Window, scenario", "{:.2f}")]
r = all_.groupby(["window", "setting", "method"], sort=False).pr_auc.mean().unstack()[
    list(BASELINES.values()) + ["FCAD", "FCAD without family frame"]]
r.index = [f"{a}, {b}" for a, b in r.index]
s += ["\n## All simulator settings (mean PR-AUC over the six scenarios)\n", md(r, "Window, setting")]
(OUT / "SUMMARY.md").write_text("\n".join(s), encoding="utf-8", newline="\n")
print("\n".join(s))
