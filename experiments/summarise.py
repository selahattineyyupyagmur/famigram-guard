"""Writes results/dev/SUMMARY.md from results/dev/scores.csv. Run: python -m experiments.summarise"""
from pathlib import Path

import pandas as pd

OUT = Path("results/dev")
d = pd.read_csv(OUT / "scores.csv", keep_default_na=False)
for c in ["pr_auc", "recall_at_1pct", "chance"]:
    d[c] = pd.to_numeric(d[c])
ORDER = ["B1 static rules", "B2 Isolation Forest", "B2 LOF"]
base = d[(d.setting == "base") & (d.level == "all")]
full = base[base.reads == "all"]


def md(df, index):
    head = "| " + " | ".join([index] + [str(c) for c in df.columns]) + " |\n" + "|---" * (len(df.columns) + 1) + "|\n"
    return head + "".join("| " + " | ".join([str(i)] + [x if isinstance(x, str) else f"{x:.3f}" for x in r]) + " |\n"
                          for i, r in zip(df.index, df.to_numpy()))


s = ["# Development results (weeks 5-6, seeds 0, 1, 2)\n",
     "**Development numbers only.** Default settings, tuning scenarios only, not evidence for RQ1-RQ3. PR-AUC is the mean "
     "over the three seeds. `results/dev/run.json` names the code commit and library versions.\n"]
for w in ("1h", "24h"):
    t = full[full.window == w]
    p = t.groupby(["method", "scenario"]).pr_auc.mean().unstack().loc[ORDER]
    p["mean"] = p.mean(axis=1)
    p.loc["chance level"] = list(t.groupby("scenario").chance.mean()) + [t.groupby("scenario").chance.mean().mean()]
    s += [f"\n## PR-AUC per scenario, {w} windows\n", md(p, "Method")]
    e = d[(d.setting == "base") & (d.reads == "all") & (d.level != "all") & (d.window == w)]
    g = e.groupby(["method", "level"])[["episodes_found", "episodes"]].sum()
    g = (g.episodes_found.astype(str) + " / " + g.episodes.astype(str)).unstack()[["low", "medium", "high"]].loc[ORDER]
    f = t.groupby("method").false_alerts_per_1000_user_days.mean().loc[ORDER]
    g["false alerts per 1,000 user-days"] = [f"{x:.1f}" for x in f]
    s += [f"\nEpisodes found (at least one alarm; threshold = 1% false positives on calibration families), {w} windows:\n",
          md(g, "Method")]
r = d[(d.level == "all") & (d.reads == "all")].groupby(["window", "setting", "method"]).pr_auc.mean().unstack()[ORDER]
r["order"] = [" > ".join(x.replace("B2 ", "").replace("B1 static rules", "B1").replace("Isolation Forest", "IF")
                         for x in row.sort_values(ascending=False).index) for _, row in r.iterrows()]
r.index = [f"{a}, {b}" for a, b in r.index]
s += ["\n## Does the ranking depend on the simulator settings? (mean PR-AUC)\n", md(r, "Window, setting")]
n = base.groupby(["window", "method", "reads"]).pr_auc.mean().unstack()[["all", "none"]]
n1 = base[base.scenario == "S1"].groupby(["window", "method", "reads"]).pr_auc.mean().unstack()[["all", "none"]]
t = pd.concat([n, n1], axis=1)
t.columns = ["mean, with reads", "mean, without reads", "S1, with reads", "S1, without reads"]
t.index = [f"{a}, {b}" for a, b in t.index]
s += ["\n## With and without read events (base setting, PR-AUC)\n", md(t, "Window, method")]
(OUT / "SUMMARY.md").write_text("\n".join(s), encoding="utf-8", newline="\n")
print("\n".join(s))
