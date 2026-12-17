# Development results of all methods (weeks 5-6, seeds 0, 1, 2)

**Development numbers only**: default hyper-parameters, tuning scenarios only, not evidence for RQ1-RQ3. Fusion weights are chosen leave-one-scenario-out, averaged over the three seeds. `run.json` names the code commit.


## PR-AUC, 1h windows, base setting

| Method | S1 | S2 | S3 | S5 | S6 | S8 | mean |
|---|---|---|---|---|---|---|---|
| B1 static rules | 0.596 | 0.010 | 0.357 | 0.004 | 0.302 | 0.010 | 0.213 |
| B2 Isolation Forest | 0.084 | 0.245 | 0.171 | 0.019 | 0.025 | 0.199 | 0.124 |
| B2 LOF | 0.234 | 0.040 | 0.093 | 0.066 | 0.030 | 0.175 | 0.106 |
| B3 DeepLog | 0.930 | 0.007 | 0.382 | 0.000 | 0.337 | 0.012 | 0.278 |
| B4 Tuor-style LSTM | 0.145 | 0.090 | 0.051 | 0.008 | 0.192 | 0.034 | 0.087 |
| FCAD | 0.869 | 0.211 | 0.040 | 0.001 | 0.577 | 0.032 | 0.289 |
| FCAD without family frame | 0.869 | 0.247 | 0.083 | 0.001 | 0.577 | 0.042 | 0.303 |
| FCAD without self frame | 0.869 | 0.211 | 0.040 | 0.001 | 0.577 | 0.032 | 0.289 |
| FCAD without population frame | 0.950 | 0.149 | 0.022 | 0.001 | 0.724 | 0.028 | 0.312 |
| FCAD without shrinkage | 0.869 | 0.137 | 0.024 | 0.001 | 0.577 | 0.030 | 0.273 |
| FCAD frames only (no GRU) | 0.469 | 0.253 | 0.259 | 0.001 | 0.446 | 0.057 | 0.247 |


Paired difference of the scenario mean, 95% t-interval over only 3 seeds (wide by construction):

| Method | FCAD minus ... |
|---|---|
| B1 static rules | +0.075 [-0.033, +0.184] |
| B2 Isolation Forest | +0.165 [+0.021, +0.309] |
| B2 LOF | +0.182 [+0.067, +0.297] |
| B3 DeepLog | +0.010 [-0.231, +0.252] |
| B4 Tuor-style LSTM | +0.202 [+0.083, +0.321] |
| FCAD without family frame | -0.015 [-0.034, +0.004] |
| FCAD without self frame | +0.000 [+0.000, +0.000] |
| FCAD without population frame | -0.024 [-0.125, +0.077] |
| FCAD without shrinkage | +0.016 [-0.018, +0.050] |
| FCAD frames only (no GRU) | +0.041 [-0.055, +0.138] |


Episodes found at the 1% threshold, 1h:

| Method | low | medium | high | false alerts per 1,000 user-days |
|---|---|---|---|---|
| B1 static rules | 2 / 36 | 18 / 36 | 30 / 36 | 34.4 |
| B2 Isolation Forest | 20 / 36 | 34 / 36 | 35 / 36 | 31.6 |
| B2 LOF | 22 / 36 | 36 / 36 | 36 / 36 | 31.1 |
| B3 DeepLog | 10 / 36 | 16 / 36 | 20 / 36 | 27.8 |
| B4 Tuor-style LSTM | 15 / 36 | 22 / 36 | 25 / 36 | 31.4 |
| FCAD | 14 / 36 | 18 / 36 | 24 / 36 | 35.5 |
| FCAD without family frame | 14 / 36 | 20 / 36 | 24 / 36 | 35.7 |
| FCAD without self frame | 14 / 36 | 18 / 36 | 24 / 36 | 35.5 |
| FCAD without population frame | 13 / 36 | 18 / 36 | 23 / 36 | 34.4 |
| FCAD without shrinkage | 13 / 36 | 17 / 36 | 24 / 36 | 36.2 |
| FCAD frames only (no GRU) | 10 / 36 | 24 / 36 | 24 / 36 | 45.2 |


By family size, 1h (episodes: 2-4: 12, 5-10: 33, 11-30: 63):

| Method | 2-4 | 5-10 | 11-30 |
|---|---|---|---|
| FCAD | 0.193 | 0.174 | 0.385 |
| FCAD without family frame | 0.194 | 0.202 | 0.402 |
| FCAD without shrinkage | 0.192 | 0.159 | 0.350 |


Each component of FCAD alone, 1h:

| Component | S1 | S2 | S3 | S5 | S6 | S8 | mean |
|---|---|---|---|---|---|---|---|
| family | 0.077 | 0.160 | 0.023 | 0.001 | 0.406 | 0.044 | 0.119 |
| family_noshrink | 0.017 | 0.173 | 0.007 | 0.001 | 0.430 | 0.035 | 0.111 |
| gru | 0.968 | 0.013 | 0.015 | 0.001 | 0.606 | 0.021 | 0.271 |
| population | 0.469 | 0.253 | 0.259 | 0.001 | 0.446 | 0.057 | 0.247 |
| self | 0.017 | 0.103 | 0.020 | 0.001 | 0.111 | 0.008 | 0.043 |


## PR-AUC, 24h windows, base setting

| Method | S1 | S2 | S3 | S5 | S6 | S8 | mean |
|---|---|---|---|---|---|---|---|
| B1 static rules | 0.524 | 0.140 | 0.406 | 0.003 | 0.703 | 0.014 | 0.298 |
| B2 Isolation Forest | 0.079 | 0.204 | 0.260 | 0.020 | 0.047 | 0.213 | 0.137 |
| B2 LOF | 0.738 | 0.065 | 0.408 | 0.047 | 0.199 | 0.216 | 0.279 |
| B3 DeepLog | 0.983 | 0.005 | 0.301 | 0.001 | 0.462 | 0.023 | 0.296 |
| B4 Tuor-style LSTM | 0.526 | 0.191 | 0.204 | 0.005 | 0.779 | 0.080 | 0.298 |
| FCAD | 0.862 | 0.458 | 0.458 | 0.001 | 1.000 | 0.031 | 0.468 |
| FCAD without family frame | 0.862 | 0.458 | 0.458 | 0.001 | 1.000 | 0.031 | 0.468 |
| FCAD without self frame | 0.845 | 0.298 | 0.074 | 0.001 | 0.890 | 0.036 | 0.357 |
| FCAD without population frame | 0.854 | 0.401 | 0.379 | 0.001 | 0.983 | 0.022 | 0.440 |
| FCAD without shrinkage | 0.862 | 0.458 | 0.458 | 0.001 | 1.000 | 0.031 | 0.468 |
| FCAD frames only (no GRU) | 0.813 | 0.434 | 0.521 | 0.002 | 0.968 | 0.034 | 0.462 |


Paired difference of the scenario mean, 95% t-interval over only 3 seeds (wide by construction):

| Method | FCAD minus ... |
|---|---|
| B1 static rules | +0.170 [+0.059, +0.280] |
| B2 Isolation Forest | +0.331 [+0.227, +0.436] |
| B2 LOF | +0.189 [+0.046, +0.333] |
| B3 DeepLog | +0.173 [+0.070, +0.275] |
| B4 Tuor-style LSTM | +0.171 [+0.093, +0.249] |
| FCAD without family frame | +0.000 [+0.000, +0.000] |
| FCAD without self frame | +0.111 [-0.043, +0.265] |
| FCAD without population frame | +0.028 [-0.017, +0.074] |
| FCAD without shrinkage | +0.000 [+0.000, +0.000] |
| FCAD frames only (no GRU) | +0.006 [+0.001, +0.012] |


Episodes found at the 1% threshold, 24h:

| Method | low | medium | high | false alerts per 1,000 user-days |
|---|---|---|---|---|
| B1 static rules | 6 / 36 | 18 / 36 | 24 / 36 | 12.6 |
| B2 Isolation Forest | 5 / 36 | 21 / 36 | 28 / 36 | 12.8 |
| B2 LOF | 10 / 36 | 24 / 36 | 31 / 36 | 9.5 |
| B3 DeepLog | 6 / 36 | 16 / 36 | 17 / 36 | 12.4 |
| B4 Tuor-style LSTM | 16 / 36 | 22 / 36 | 31 / 36 | 8.6 |
| FCAD | 17 / 36 | 24 / 36 | 28 / 36 | 11.4 |
| FCAD without family frame | 17 / 36 | 24 / 36 | 28 / 36 | 11.4 |
| FCAD without self frame | 14 / 36 | 20 / 36 | 24 / 36 | 13.0 |
| FCAD without population frame | 14 / 36 | 24 / 36 | 26 / 36 | 10.3 |
| FCAD without shrinkage | 17 / 36 | 24 / 36 | 28 / 36 | 11.4 |
| FCAD frames only (no GRU) | 17 / 36 | 24 / 36 | 30 / 36 | 10.4 |


By family size, 24h (episodes: 2-4: 12, 5-10: 33, 11-30: 63):

| Method | 2-4 | 5-10 | 11-30 |
|---|---|---|---|
| FCAD | 0.290 | 0.440 | 0.553 |
| FCAD without family frame | 0.290 | 0.440 | 0.553 |
| FCAD without shrinkage | 0.290 | 0.440 | 0.553 |


Each component of FCAD alone, 24h:

| Component | S1 | S2 | S3 | S5 | S6 | S8 | mean |
|---|---|---|---|---|---|---|---|
| family | 0.553 | 0.131 | 0.099 | 0.002 | 0.656 | 0.029 | 0.245 |
| family_noshrink | 0.568 | 0.165 | 0.036 | 0.001 | 0.703 | 0.015 | 0.248 |
| gru | 1.000 | 0.042 | 0.011 | 0.001 | 0.712 | 0.018 | 0.297 |
| population | 0.695 | 0.282 | 0.301 | 0.001 | 0.774 | 0.071 | 0.354 |
| self | 0.743 | 0.397 | 0.453 | 0.002 | 0.935 | 0.016 | 0.424 |


## Explanations: share of correct alerts whose top features belong to the families named in the frozen scenario

| Window, scenario | alerts | first_in | any_in | all_in |
|---|---|---|---|---|
| 1h, S1 | 82 | 1.00 | 1.00 | 0.98 |
| 1h, S2 | 18 | 0.33 | 1.00 | 0.28 |
| 1h, S3 | 20 | 1.00 | 1.00 | 0.15 |
| 1h, S6 | 63 | 1.00 | 1.00 | 0.35 |
| 24h, S1 | 18 | 1.00 | 1.00 | 0.94 |
| 24h, S2 | 16 | 0.62 | 1.00 | 0.25 |
| 24h, S3 | 12 | 1.00 | 1.00 | 0.08 |
| 24h, S6 | 18 | 1.00 | 1.00 | 0.56 |
| 24h, S8 | 5 | 0.60 | 1.00 | 0.00 |


## All simulator settings (mean PR-AUC over the six scenarios)

| Window, setting | B1 static rules | B2 Isolation Forest | B2 LOF | B3 DeepLog | B4 Tuor-style LSTM | FCAD | FCAD without family frame |
|---|---|---|---|---|---|---|---|
| 1h, base | 0.213 | 0.124 | 0.106 | 0.278 | 0.087 | 0.289 | 0.303 |
| 1h, quiet | 0.235 | 0.237 | 0.222 | 0.245 | 0.094 | 0.315 | 0.334 |
| 1h, tester_week | 0.197 | 0.161 | 0.108 | 0.272 | 0.074 | 0.274 | 0.283 |
| 1h, night_owls | 0.214 | 0.157 | 0.148 | 0.295 | 0.086 | 0.291 | 0.302 |
| 1h, unrelated_families | 0.201 | 0.186 | 0.102 | 0.281 | 0.087 | 0.318 | 0.328 |
| 1h, busy | 0.185 | 0.107 | 0.090 | 0.228 | 0.065 | 0.302 | 0.302 |
| 24h, base | 0.298 | 0.137 | 0.279 | 0.296 | 0.298 | 0.468 | 0.468 |
| 24h, quiet | 0.365 | 0.223 | 0.251 | 0.284 | 0.275 | 0.465 | 0.465 |
| 24h, tester_week | 0.271 | 0.149 | 0.201 | 0.291 | 0.308 | 0.410 | 0.410 |
| 24h, night_owls | 0.304 | 0.107 | 0.244 | 0.306 | 0.355 | 0.463 | 0.463 |
| 24h, unrelated_families | 0.307 | 0.137 | 0.174 | 0.318 | 0.353 | 0.468 | 0.468 |
| 24h, busy | 0.201 | 0.069 | 0.240 | 0.211 | 0.376 | 0.485 | 0.491 |
