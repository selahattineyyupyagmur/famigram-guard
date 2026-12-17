# Hyper-parameter search, plan (17 December 2026, written before the first search run)

**Goal:** every method gets the same chance, so that the comparison with FCAD is fair. Planned for 3 January 2027.

## Rules

1. Data: development period only (weeks 5-6), base setting of simulator version 2, seeds 0, 1, 2. Weeks 7-8, seeds 100-109, S4, S7 and
   X1-X8 are not touched.
2. Budget: **30 configurations per method**, drawn at random from the space below (fixed random seed 2027). A method with fewer than 30
   possible configurations gets all of them.
3. Each window length (1 h, 24 h) has its own best configuration, for every method.
4. Selection, the same for all methods: mean PR-AUC over the three seeds. **Leave one scenario out**: the configuration that is used for
   scenario s is chosen on the other five tuning scenarios. For the held-out and external scenarios all six are used.
5. For FCAD the fusion weights are chosen inside the same step, on the same five scenarios.
6. After the search the configuration is frozen in one file with a hash (checkpoint C3). Nothing is changed afterwards.
7. All 30 results of every method are committed, not only the best one.

## Search space

| Method | Space |
|---|---|
| B1 static rules | percentile 90, 95, 97.5, 99, 99.5, 99.9 |
| B2 Isolation Forest | trees 100, 300; rows per tree 256, 1024, 4096; features per tree 50%, 100% |
| B2 LOF | neighbours 5, 10, 20, 35, 50, 100 |
| B3 DeepLog | hidden 32, 64, 128; layers 1, 2; learning rate 1e-3, 3e-3, 3e-4; history 16, 32, 64; top-g 3, 5, 9, 15 |
| B4 Tuor-style LSTM | hidden 32, 64, 128; learning rate 1e-3, 3e-3, 1e-2; epochs 6, 12, 24; batch 64, 128 |
| FCAD | GRU hidden 32, 64, 128; layers 1, 2; learning rate 1e-3, 3e-3, 3e-4; sequence length 32, 64, 128; half-life 3, 7, 14 days; K 2, 5, 10, 20 |

FCAD keeps its own structure: no new feature, frame or rule is added because a scenario (for example S5 or S8) goes badly.

**Known imbalance that stays:** FCAD also chooses four fusion weights, so it has more freedom than the baselines. As a check, the result of
FCAD with four equal weights is reported next to it.

## Details added before the first run (17 December 2026)

- Two configurations that differ only in a value that is not trained (top-g, half-life, K) share one trained model. This saves time
  and does not change the number of configurations.
- Not searched, for FCAD and B3 alike: 3 training epochs, batch size 128. B2 LOF keeps its limit of 20,000 training rows.
- **Ablations of FCAD** use the hyper-parameters chosen for FCAD, only their fusion weights are chosen again. Because the first
  development runs showed no benefit of the family frame, the version without it is also searched on its own (same 30 configurations).
  So the family frame is compared with the strongest version without it.
- The result with default settings is reported next to the tuned result.
- A tie is won by the configuration that was drawn first.
