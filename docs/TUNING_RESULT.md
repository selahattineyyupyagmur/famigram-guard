# Result of the hyper-parameter search (18 December 2026)

Rules: `plans/TUNING_PLAN.md` (written before the search). Numbers: `results/tuning/SUMMARY.md`. Frozen configuration:
`configs/FINAL_CONFIG.json`, SHA-256 in `FINAL_CONFIG.sha256`. Development period, seeds 0-2, simulator version 2, six tuning scenarios.
**Development numbers, not the final result.**

Mean PR-AUC over the six scenarios; the configuration used for a scenario is chosen without that scenario.

| | 24 h, default | 24 h, searched | 1 h, default | 1 h, searched |
|---|---|---|---|---|
| FCAD | 0.469 | **0.498** | 0.290 | 0.359 |
| B1 static rules | 0.298 | 0.294 | 0.213 | 0.297 |
| B2 Isolation Forest | 0.115 | 0.395 | 0.109 | **0.435** |
| B2 LOF | 0.264 | 0.365 | 0.106 | 0.276 |
| B3 DeepLog | 0.243 | 0.261 | 0.215 | 0.164 |
| B4 Tuor-style LSTM | 0.292 | 0.451 | 0.090 | 0.212 |

1. **24 h:** FCAD stays first. The lead over the best baseline (B4) shrinks from 0.17 to 0.05 (95% t-interval over 3 seeds
   +0.009 to +0.085).
2. **1 h:** Isolation Forest is now first (FCAD minus IF -0.075, interval -0.216 to +0.065). FCAD no longer leads with hourly windows.
3. **Family frame:** in every chosen configuration its weight is 0, except in one ablation (FCAD without the population frame, 1 h: 0.1).
   The version without the family frame searched on its own gives the same numbers. The main hypothesis is not supported on the
   development data.
4. **A search can make a method worse on new scenarios.** B3 DeepLog falls with 1 h windows (0.215 -> 0.164), because the
   configuration that is best on five scenarios is worse on the sixth one.
5. **The search space was too small for some baselines.** Several chosen values lie on the edge of the space: B1 percentile 99.9, IF
   4,096 rows per tree, LOF 100 neighbours, B4 the smallest model and the fewest epochs. A wider space could make them better. The
   space was fixed before the search and is not widened now, because then the search would depend on its own result. This is a
   limitation of the comparison.
6. **Stability:** the 30 FCAD trials lie close together (24 h: 0.473-0.506). Isolation Forest varies strongly between seeds (24 h
   difference interval -0.307 to +0.512).
7. Check: the trials with default settings give the earlier numbers of `results/fcad_dev_v2` (difference at most 0.0001).

**Frozen.** `configs/FINAL_CONFIG.json` holds, for each method and window, the configuration chosen on all six tuning scenarios. It is
used once in the final run (seeds 100-109, weeks 7-8, S4, S7, X1-X8) and not changed.
