# Development results of all methods (weeks 5-6, seeds 0, 1, 2)

**Development numbers only**: default hyper-parameters, tuning scenarios only, not evidence for RQ1-RQ3. Fusion weights are chosen leave-one-scenario-out, averaged over the three seeds. `run.json` names the code commit.


## PR-AUC, 1h windows, base setting

| Method | S1 | S2 | S3 | S5 | S6 | S8 | mean |
|---|---|---|---|---|---|---|---|
| B1 static rules | 0.596 | 0.010 | 0.356 | 0.004 | 0.302 | 0.010 | 0.213 |
| B2 Isolation Forest | 0.068 | 0.158 | 0.211 | 0.012 | 0.026 | 0.179 | 0.109 |
| B2 LOF | 0.254 | 0.030 | 0.108 | 0.019 | 0.024 | 0.200 | 0.106 |
| B3 DeepLog | 0.931 | 0.007 | 0.003 | 0.000 | 0.335 | 0.011 | 0.215 |
| B4 Tuor-style LSTM | 0.155 | 0.090 | 0.050 | 0.008 | 0.198 | 0.038 | 0.090 |
| FCAD | 0.870 | 0.213 | 0.045 | 0.001 | 0.580 | 0.032 | 0.290 |
| FCAD without family frame | 0.870 | 0.242 | 0.101 | 0.001 | 0.580 | 0.043 | 0.306 |
| FCAD without self frame | 0.870 | 0.213 | 0.045 | 0.001 | 0.580 | 0.032 | 0.290 |
| FCAD without population frame | 0.948 | 0.150 | 0.025 | 0.001 | 0.729 | 0.028 | 0.313 |
| FCAD without shrinkage | 0.870 | 0.150 | 0.014 | 0.001 | 0.580 | 0.043 | 0.276 |
| FCAD frames only (no GRU) | 0.483 | 0.247 | 0.275 | 0.001 | 0.447 | 0.058 | 0.252 |


Paired difference of the scenario mean, 95% t-interval over only 3 seeds (wide by construction):

| Method | FCAD minus ... |
|---|---|
| B1 static rules | +0.077 [-0.031, +0.185] |
| B2 Isolation Forest | +0.181 [+0.122, +0.240] |
| B2 LOF | +0.184 [+0.056, +0.313] |
| B3 DeepLog | +0.075 [-0.038, +0.189] |
| B4 Tuor-style LSTM | +0.200 [+0.062, +0.338] |
| FCAD without family frame | -0.016 [-0.039, +0.007] |
| FCAD without self frame | +0.000 [+0.000, +0.000] |
| FCAD without population frame | -0.024 [-0.123, +0.076] |
| FCAD without shrinkage | +0.014 [-0.023, +0.051] |
| FCAD frames only (no GRU) | +0.038 [-0.063, +0.139] |


Episodes found at the 1% threshold, 1h:

| Method | low | medium | high | false alerts per 1,000 user-days |
|---|---|---|---|---|
| B1 static rules | 4 / 36 | 18 / 36 | 30 / 36 | 34.4 |
| B2 Isolation Forest | 18 / 36 | 29 / 36 | 35 / 36 | 32.3 |
| B2 LOF | 21 / 36 | 35 / 36 | 36 / 36 | 30.9 |
| B3 DeepLog | 7 / 36 | 12 / 36 | 20 / 36 | 26.3 |
| B4 Tuor-style LSTM | 19 / 36 | 24 / 36 | 27 / 36 | 32.6 |
| FCAD | 14 / 36 | 18 / 36 | 24 / 36 | 35.3 |
| FCAD without family frame | 14 / 36 | 20 / 36 | 24 / 36 | 35.4 |
| FCAD without self frame | 14 / 36 | 18 / 36 | 24 / 36 | 35.3 |
| FCAD without population frame | 13 / 36 | 18 / 36 | 23 / 36 | 34.6 |
| FCAD without shrinkage | 13 / 36 | 17 / 36 | 20 / 36 | 35.6 |
| FCAD frames only (no GRU) | 11 / 36 | 24 / 36 | 24 / 36 | 45.0 |


By family size, 1h (episodes: 2-4: 12, 5-10: 33, 11-30: 63):

| Method | 2-4 | 5-10 | 11-30 |
|---|---|---|---|
| FCAD | 0.196 | 0.175 | 0.386 |
| FCAD without family frame | 0.197 | 0.202 | 0.408 |
| FCAD without shrinkage | 0.194 | 0.160 | 0.350 |


Each component of FCAD alone, 1h:

| Component | S1 | S2 | S3 | S5 | S6 | S8 | mean |
|---|---|---|---|---|---|---|---|
| family | 0.080 | 0.160 | 0.024 | 0.001 | 0.406 | 0.045 | 0.119 |
| family_noshrink | 0.017 | 0.173 | 0.007 | 0.001 | 0.430 | 0.035 | 0.110 |
| gru | 0.967 | 0.012 | 0.016 | 0.001 | 0.616 | 0.020 | 0.272 |
| population | 0.483 | 0.247 | 0.275 | 0.001 | 0.447 | 0.058 | 0.252 |
| self | 0.018 | 0.103 | 0.021 | 0.001 | 0.110 | 0.008 | 0.043 |


## PR-AUC, 24h windows, base setting

| Method | S1 | S2 | S3 | S5 | S6 | S8 | mean |
|---|---|---|---|---|---|---|---|
| B1 static rules | 0.524 | 0.140 | 0.406 | 0.003 | 0.703 | 0.014 | 0.298 |
| B2 Isolation Forest | 0.080 | 0.192 | 0.173 | 0.014 | 0.023 | 0.207 | 0.115 |
| B2 LOF | 0.747 | 0.043 | 0.437 | 0.031 | 0.151 | 0.175 | 0.264 |
| B3 DeepLog | 0.983 | 0.005 | 0.004 | 0.001 | 0.440 | 0.022 | 0.243 |
| B4 Tuor-style LSTM | 0.514 | 0.187 | 0.200 | 0.005 | 0.767 | 0.077 | 0.292 |
| FCAD | 0.863 | 0.456 | 0.460 | 0.001 | 1.000 | 0.032 | 0.469 |
| FCAD without family frame | 0.863 | 0.456 | 0.460 | 0.001 | 1.000 | 0.032 | 0.469 |
| FCAD without self frame | 0.915 | 0.297 | 0.076 | 0.001 | 0.890 | 0.036 | 0.369 |
| FCAD without population frame | 0.927 | 0.401 | 0.379 | 0.001 | 0.975 | 0.022 | 0.451 |
| FCAD without shrinkage | 0.863 | 0.456 | 0.460 | 0.001 | 1.000 | 0.032 | 0.469 |
| FCAD frames only (no GRU) | 0.816 | 0.442 | 0.521 | 0.002 | 0.972 | 0.039 | 0.465 |


Paired difference of the scenario mean, 95% t-interval over only 3 seeds (wide by construction):

| Method | FCAD minus ... |
|---|---|
| B1 static rules | +0.170 [+0.057, +0.283] |
| B2 Isolation Forest | +0.354 [+0.228, +0.480] |
| B2 LOF | +0.205 [+0.078, +0.331] |
| B3 DeepLog | +0.226 [+0.189, +0.264] |
| B4 Tuor-style LSTM | +0.177 [+0.079, +0.275] |
| FCAD without family frame | +0.000 [+0.000, +0.000] |
| FCAD without self frame | +0.100 [-0.040, +0.239] |
| FCAD without population frame | +0.018 [-0.018, +0.054] |
| FCAD without shrinkage | +0.000 [+0.000, +0.000] |
| FCAD frames only (no GRU) | +0.003 [+0.001, +0.005] |


Episodes found at the 1% threshold, 24h:

| Method | low | medium | high | false alerts per 1,000 user-days |
|---|---|---|---|---|
| B1 static rules | 6 / 36 | 18 / 36 | 24 / 36 | 12.6 |
| B2 Isolation Forest | 5 / 36 | 22 / 36 | 29 / 36 | 12.7 |
| B2 LOF | 10 / 36 | 22 / 36 | 31 / 36 | 9.2 |
| B3 DeepLog | 6 / 36 | 12 / 36 | 13 / 36 | 12.7 |
| B4 Tuor-style LSTM | 15 / 36 | 22 / 36 | 31 / 36 | 8.8 |
| FCAD | 17 / 36 | 24 / 36 | 28 / 36 | 11.2 |
| FCAD without family frame | 17 / 36 | 24 / 36 | 28 / 36 | 11.2 |
| FCAD without self frame | 14 / 36 | 20 / 36 | 24 / 36 | 13.0 |
| FCAD without population frame | 13 / 36 | 24 / 36 | 25 / 36 | 10.7 |
| FCAD without shrinkage | 17 / 36 | 24 / 36 | 28 / 36 | 11.2 |
| FCAD frames only (no GRU) | 16 / 36 | 25 / 36 | 30 / 36 | 10.8 |


By family size, 24h (episodes: 2-4: 12, 5-10: 33, 11-30: 63):

| Method | 2-4 | 5-10 | 11-30 |
|---|---|---|---|
| FCAD | 0.290 | 0.442 | 0.553 |
| FCAD without family frame | 0.290 | 0.442 | 0.553 |
| FCAD without shrinkage | 0.290 | 0.442 | 0.553 |


Each component of FCAD alone, 24h:

| Component | S1 | S2 | S3 | S5 | S6 | S8 | mean |
|---|---|---|---|---|---|---|---|
| family | 0.554 | 0.131 | 0.099 | 0.001 | 0.656 | 0.029 | 0.245 |
| family_noshrink | 0.568 | 0.165 | 0.036 | 0.001 | 0.703 | 0.015 | 0.248 |
| gru | 1.000 | 0.038 | 0.012 | 0.001 | 0.709 | 0.018 | 0.296 |
| population | 0.696 | 0.281 | 0.302 | 0.001 | 0.774 | 0.071 | 0.354 |
| self | 0.743 | 0.400 | 0.453 | 0.002 | 0.935 | 0.016 | 0.425 |


## Explanations: share of correct alerts whose top features belong to the families named in the frozen scenario

| Window, scenario | alerts | first_in | any_in | all_in |
|---|---|---|---|---|
| 1h, S1 | 83 | 1.00 | 1.00 | 0.98 |
| 1h, S2 | 18 | 0.33 | 1.00 | 0.28 |
| 1h, S3 | 21 | 1.00 | 1.00 | 0.14 |
| 1h, S6 | 63 | 1.00 | 1.00 | 0.37 |
| 24h, S1 | 18 | 1.00 | 1.00 | 0.94 |
| 24h, S2 | 16 | 0.62 | 1.00 | 0.25 |
| 24h, S3 | 12 | 1.00 | 1.00 | 0.08 |
| 24h, S6 | 18 | 1.00 | 1.00 | 0.56 |
| 24h, S8 | 5 | 0.60 | 1.00 | 0.00 |


## All simulator settings (mean PR-AUC over the six scenarios)

| Window, setting | B1 static rules | B2 Isolation Forest | B2 LOF | B3 DeepLog | B4 Tuor-style LSTM | FCAD | FCAD without family frame |
|---|---|---|---|---|---|---|---|
| 1h, base | 0.213 | 0.109 | 0.106 | 0.215 | 0.090 | 0.290 | 0.306 |
| 1h, no_heartbeats | 0.210 | 0.163 | 0.150 | 0.224 | 0.089 | 0.318 | 0.333 |
| 1h, quiet | 0.236 | 0.205 | 0.208 | 0.280 | 0.083 | 0.325 | 0.348 |
| 1h, tester_week | 0.197 | 0.151 | 0.120 | 0.259 | 0.076 | 0.273 | 0.289 |
| 1h, night_owls | 0.214 | 0.136 | 0.172 | 0.278 | 0.080 | 0.293 | 0.305 |
| 1h, unrelated_families | 0.202 | 0.144 | 0.105 | 0.249 | 0.085 | 0.319 | 0.331 |
| 1h, busy | 0.185 | 0.101 | 0.125 | 0.231 | 0.078 | 0.322 | 0.322 |
| 24h, base | 0.298 | 0.115 | 0.264 | 0.243 | 0.292 | 0.469 | 0.469 |
| 24h, no_heartbeats | 0.298 | 0.148 | 0.337 | 0.261 | 0.282 | 0.451 | 0.451 |
| 24h, quiet | 0.365 | 0.222 | 0.243 | 0.328 | 0.289 | 0.484 | 0.484 |
| 24h, tester_week | 0.271 | 0.165 | 0.183 | 0.281 | 0.302 | 0.414 | 0.414 |
| 24h, night_owls | 0.304 | 0.115 | 0.231 | 0.301 | 0.338 | 0.468 | 0.468 |
| 24h, unrelated_families | 0.307 | 0.147 | 0.164 | 0.281 | 0.351 | 0.468 | 0.468 |
| 24h, busy | 0.201 | 0.070 | 0.242 | 0.198 | 0.373 | 0.502 | 0.502 |
