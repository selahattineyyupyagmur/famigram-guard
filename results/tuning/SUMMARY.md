# Hyper-parameter search with the same budget for every method

Rules: `plans/TUNING_PLAN.md`, written before the search. Development period, seeds 0-2, simulator version 2. Configuration and fusion weights are chosen without the scenario they are scored on. **Development numbers, not the final result.** All trials: `trials.csv`.


## PR-AUC after the search, 1h windows

| Method | S1 | S2 | S3 | S5 | S6 | S8 | mean | default settings | false alerts per 1,000 user-days |
|---|---|---|---|---|---|---|---|---|---|
| B1 static rules | 0.709 | 0.039 | 0.554 | 0.012 | 0.453 | 0.013 | 0.297 | 0.213 | 38.7 |
| B2 Isolation Forest | 0.763 | 0.442 | 0.680 | 0.049 | 0.299 | 0.374 | 0.435 | 0.109 | 29.6 |
| B2 LOF | 0.782 | 0.145 | 0.320 | 0.019 | 0.271 | 0.119 | 0.276 | 0.106 | 31.1 |
| B3 DeepLog | 0.837 | 0.001 | 0.001 | 0.000 | 0.141 | 0.007 | 0.164 | 0.215 | 30.3 |
| B4 Tuor-style LSTM | 0.466 | 0.203 | 0.231 | 0.006 | 0.316 | 0.051 | 0.212 | 0.090 | 35.2 |
| FCAD | 0.967 | 0.220 | 0.150 | 0.001 | 0.779 | 0.038 | 0.359 | 0.290 | 41.5 |
| FCAD without family frame | 0.967 | 0.220 | 0.150 | 0.001 | 0.779 | 0.038 | 0.359 | 0.306 | 41.5 |
| FCAD without self frame | 0.967 | 0.220 | 0.150 | 0.001 | 0.779 | 0.038 | 0.359 | 0.290 | 41.5 |
| FCAD without population frame | 0.981 | 0.170 | 0.054 | 0.001 | 0.825 | 0.025 | 0.343 | 0.313 | 38.8 |
| FCAD without shrinkage | 0.967 | 0.220 | 0.150 | 0.001 | 0.779 | 0.038 | 0.359 | 0.276 | 41.5 |
| FCAD frames only (no GRU) | 0.483 | 0.247 | 0.275 | 0.001 | 0.447 | 0.058 | 0.252 | 0.252 | 45.0 |
| FCAD without family frame, own search | 0.967 | 0.220 | 0.150 | 0.001 | 0.779 | 0.038 | 0.359 |  | 41.5 |
| FCAD with equal weights | 0.395 | 0.225 | 0.085 | 0.001 | 0.433 | 0.035 | 0.196 |  | 38.3 |


Paired difference of the scenario mean, 95% t-interval over only 3 seeds:

| Method | FCAD minus ... |
|---|---|
| B1 static rules | +0.062 [+0.010, +0.115] |
| B2 Isolation Forest | -0.075 [-0.216, +0.065] |
| B2 LOF | +0.083 [+0.001, +0.165] |
| B3 DeepLog | +0.195 [+0.163, +0.227] |
| B4 Tuor-style LSTM | +0.147 [+0.021, +0.273] |
| FCAD without family frame | +0.000 [+0.000, +0.000] |
| FCAD without self frame | +0.000 [+0.000, +0.000] |
| FCAD without population frame | +0.016 [-0.053, +0.086] |
| FCAD without shrinkage | +0.000 [+0.000, +0.000] |
| FCAD frames only (no GRU) | +0.107 [+0.049, +0.165] |
| FCAD without family frame, own search | +0.000 [+0.000, +0.000] |
| FCAD with equal weights | +0.164 [+0.142, +0.185] |


Spread over the trials (mean PR-AUC over all six scenarios; for FCAD with the best weights of each trial). The maximum is optimistic, because it is chosen on the same scenarios:

| Method | count | min | median | max |
|---|---|---|---|---|
| B1 static rules | 6 | 0.213 | 0.248 | 0.297 |
| B2 Isolation Forest | 12 | 0.109 | 0.257 | 0.435 |
| B2 LOF | 6 | 0.106 | 0.114 | 0.276 |
| B3 DeepLog | 30 | 0.198 | 0.248 | 0.291 |
| B4 Tuor-style LSTM | 30 | 0.055 | 0.083 | 0.212 |
| FCAD | 30 | 0.300 | 0.335 | 0.396 |


## PR-AUC after the search, 24h windows

| Method | S1 | S2 | S3 | S5 | S6 | S8 | mean | default settings | false alerts per 1,000 user-days |
|---|---|---|---|---|---|---|---|---|---|
| B1 static rules | 0.524 | 0.032 | 0.470 | 0.004 | 0.718 | 0.017 | 0.294 | 0.298 | 16.5 |
| B2 Isolation Forest | 0.706 | 0.337 | 0.559 | 0.043 | 0.325 | 0.403 | 0.395 | 0.115 | 11.4 |
| B2 LOF | 0.930 | 0.107 | 0.566 | 0.045 | 0.459 | 0.083 | 0.365 | 0.264 | 9.2 |
| B3 DeepLog | 1.000 | 0.198 | 0.001 | 0.001 | 0.358 | 0.005 | 0.261 | 0.243 | 8.6 |
| B4 Tuor-style LSTM | 0.784 | 0.356 | 0.448 | 0.008 | 0.898 | 0.209 | 0.451 | 0.292 | 8.7 |
| FCAD | 0.974 | 0.460 | 0.509 | 0.001 | 1.000 | 0.043 | 0.498 | 0.469 | 10.6 |
| FCAD without family frame | 0.974 | 0.460 | 0.509 | 0.001 | 1.000 | 0.043 | 0.498 | 0.469 | 10.6 |
| FCAD without self frame | 1.000 | 0.302 | 0.229 | 0.001 | 0.918 | 0.073 | 0.421 | 0.369 | 13.4 |
| FCAD without population frame | 1.000 | 0.435 | 0.455 | 0.001 | 0.986 | 0.029 | 0.485 | 0.451 | 11.1 |
| FCAD without shrinkage | 0.974 | 0.460 | 0.509 | 0.001 | 1.000 | 0.043 | 0.498 | 0.469 | 10.6 |
| FCAD frames only (no GRU) | 0.816 | 0.442 | 0.521 | 0.002 | 0.972 | 0.039 | 0.465 | 0.465 | 10.8 |
| FCAD without family frame, own search | 0.974 | 0.460 | 0.509 | 0.001 | 1.000 | 0.043 | 0.498 |  | 10.6 |
| FCAD with equal weights | 0.864 | 0.394 | 0.451 | 0.002 | 1.000 | 0.041 | 0.458 |  | 11.8 |


Paired difference of the scenario mean, 95% t-interval over only 3 seeds:

| Method | FCAD minus ... |
|---|---|
| B1 static rules | +0.204 [+0.102, +0.306] |
| B2 Isolation Forest | +0.102 [-0.307, +0.512] |
| B2 LOF | +0.133 [+0.037, +0.229] |
| B3 DeepLog | +0.237 [+0.152, +0.322] |
| B4 Tuor-style LSTM | +0.047 [+0.009, +0.085] |
| FCAD without family frame | +0.000 [+0.000, +0.000] |
| FCAD without self frame | +0.077 [-0.052, +0.207] |
| FCAD without population frame | +0.013 [-0.018, +0.044] |
| FCAD without shrinkage | +0.000 [+0.000, +0.000] |
| FCAD frames only (no GRU) | +0.033 [+0.018, +0.047] |
| FCAD without family frame, own search | +0.000 [+0.000, +0.000] |
| FCAD with equal weights | +0.039 [-0.003, +0.082] |


Spread over the trials (mean PR-AUC over all six scenarios; for FCAD with the best weights of each trial). The maximum is optimistic, because it is chosen on the same scenarios:

| Method | count | min | median | max |
|---|---|---|---|---|
| B1 static rules | 6 | 0.234 | 0.273 | 0.315 |
| B2 Isolation Forest | 12 | 0.115 | 0.285 | 0.407 |
| B2 LOF | 6 | 0.252 | 0.267 | 0.365 |
| B3 DeepLog | 30 | 0.141 | 0.252 | 0.334 |
| B4 Tuor-style LSTM | 30 | 0.271 | 0.321 | 0.451 |
| FCAD | 30 | 0.473 | 0.490 | 0.506 |


## Configuration for the held-out and external scenarios

| Window | Method | Configuration | Weights self / family / population / GRU |
|---|---|---|---|
| 1h | B1 static rules | percentile 99.9 |  |
| 1h | B2 Isolation Forest | trees 100, rows 4096, features 1.0 |  |
| 1h | B2 LOF | k 100 |  |
| 1h | B3 DeepLog | hidden 32, layers 2, lr 0.0003, length 32, top_g 5 |  |
| 1h | B4 Tuor-style LSTM | hidden 32, lr 0.001, epochs 6, batch 128 |  |
| 1h | FCAD | hidden 32, layers 2, lr 0.003, length 32, half_life 14.0, pseudo 2.0 | 0.0 / 0.0 / 0.2 / 0.8 |
| 1h | FCAD without family frame | hidden 32, layers 2, lr 0.003, length 32, half_life 14.0, pseudo 2.0 | 0.0 / 0.0 / 0.2 / 0.8 |
| 1h | FCAD without self frame | hidden 32, layers 2, lr 0.003, length 32, half_life 14.0, pseudo 2.0 | 0.0 / 0.0 / 0.2 / 0.8 |
| 1h | FCAD without population frame | hidden 32, layers 2, lr 0.003, length 32, half_life 14.0, pseudo 2.0 | 0.0 / 0.1 / 0.0 / 0.9 |
| 1h | FCAD without shrinkage | hidden 32, layers 2, lr 0.003, length 32, half_life 14.0, pseudo 2.0 | 0.0 / 0.0 / 0.2 / 0.8 |
| 1h | FCAD frames only (no GRU) | hidden 32, layers 2, lr 0.003, length 32, half_life 14.0, pseudo 2.0 | 0.0 / 0.0 / 1.0 / 0.0 |
| 1h | FCAD without family frame, own search | hidden 32, layers 2, lr 0.003, length 32, half_life 14.0, pseudo 2.0 | 0.0 / 0.0 / 0.2 / 0.8 |
| 1h | FCAD with equal weights | hidden 64, layers 2, lr 0.003, length 32, half_life 3.0, pseudo 10.0 | 0.25 / 0.25 / 0.25 / 0.25 |
| 24h | B1 static rules | percentile 99.9 |  |
| 24h | B2 Isolation Forest | trees 300, rows 4096, features 0.5 |  |
| 24h | B2 LOF | k 100 |  |
| 24h | B3 DeepLog | hidden 64, layers 2, lr 0.003, length 16, top_g 15 |  |
| 24h | B4 Tuor-style LSTM | hidden 32, lr 0.001, epochs 6, batch 128 |  |
| 24h | FCAD | hidden 128, layers 1, lr 0.003, length 32, half_life 7.0, pseudo 5.0 | 0.3 / 0.0 / 0.3 / 0.4 |
| 24h | FCAD without family frame | hidden 128, layers 1, lr 0.003, length 32, half_life 7.0, pseudo 5.0 | 0.3 / 0.0 / 0.3 / 0.4 |
| 24h | FCAD without self frame | hidden 128, layers 1, lr 0.003, length 32, half_life 7.0, pseudo 5.0 | 0.0 / 0.0 / 0.5 / 0.5 |
| 24h | FCAD without population frame | hidden 128, layers 1, lr 0.003, length 32, half_life 7.0, pseudo 5.0 | 0.3 / 0.1 / 0.0 / 0.6 |
| 24h | FCAD without shrinkage | hidden 128, layers 1, lr 0.003, length 32, half_life 7.0, pseudo 5.0 | 0.3 / 0.0 / 0.3 / 0.4 |
| 24h | FCAD frames only (no GRU) | hidden 128, layers 1, lr 0.003, length 32, half_life 7.0, pseudo 5.0 | 0.4 / 0.0 / 0.6 / 0.0 |
| 24h | FCAD without family frame, own search | hidden 128, layers 1, lr 0.003, length 32, half_life 7.0, pseudo 5.0 | 0.3 / 0.0 / 0.3 / 0.4 |
| 24h | FCAD with equal weights | hidden 128, layers 1, lr 0.003, length 64, half_life 7.0, pseudo 10.0 | 0.25 / 0.25 / 0.25 / 0.25 |
