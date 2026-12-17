# Development results (weeks 5-6, seeds 0, 1, 2)

**Development numbers only.** Default settings, tuning scenarios only, not evidence for RQ1-RQ3. PR-AUC is the mean over the three seeds. `results/dev/run.json` names the code commit and library versions.


## PR-AUC per scenario, 1h windows

| Method | S1 | S2 | S3 | S5 | S6 | S8 | mean |
|---|---|---|---|---|---|---|---|
| B1 static rules | 0.596 | 0.010 | 0.357 | 0.004 | 0.302 | 0.010 | 0.213 |
| B2 Isolation Forest | 0.084 | 0.245 | 0.171 | 0.019 | 0.025 | 0.199 | 0.124 |
| B2 LOF | 0.234 | 0.040 | 0.093 | 0.066 | 0.030 | 0.175 | 0.106 |
| chance level | 0.001 | 0.001 | 0.001 | 0.000 | 0.001 | 0.007 | 0.002 |


Episodes found (at least one alarm; threshold = 1% false positives on calibration families), 1h windows:

| Method | low | medium | high | false alerts per 1,000 user-days |
|---|---|---|---|---|
| B1 static rules | 2 / 36 | 18 / 36 | 30 / 36 | 34.4 |
| B2 Isolation Forest | 20 / 36 | 34 / 36 | 35 / 36 | 31.6 |
| B2 LOF | 22 / 36 | 36 / 36 | 36 / 36 | 31.1 |


## PR-AUC per scenario, 24h windows

| Method | S1 | S2 | S3 | S5 | S6 | S8 | mean |
|---|---|---|---|---|---|---|---|
| B1 static rules | 0.524 | 0.140 | 0.406 | 0.003 | 0.703 | 0.014 | 0.298 |
| B2 Isolation Forest | 0.079 | 0.204 | 0.260 | 0.020 | 0.047 | 0.213 | 0.137 |
| B2 LOF | 0.738 | 0.065 | 0.408 | 0.047 | 0.199 | 0.216 | 0.279 |
| chance level | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | 0.006 | 0.002 |


Episodes found (at least one alarm; threshold = 1% false positives on calibration families), 24h windows:

| Method | low | medium | high | false alerts per 1,000 user-days |
|---|---|---|---|---|
| B1 static rules | 6 / 36 | 18 / 36 | 24 / 36 | 12.6 |
| B2 Isolation Forest | 5 / 36 | 21 / 36 | 28 / 36 | 12.8 |
| B2 LOF | 10 / 36 | 24 / 36 | 31 / 36 | 9.5 |


## Does the ranking depend on the simulator settings? (mean PR-AUC)

| Window, setting | B1 static rules | B2 Isolation Forest | B2 LOF | order |
|---|---|---|---|---|
| 1h, base | 0.213 | 0.124 | 0.106 | B1 > IF > LOF |
| 1h, busy | 0.185 | 0.107 | 0.090 | B1 > IF > LOF |
| 1h, night_owls | 0.214 | 0.157 | 0.148 | B1 > IF > LOF |
| 1h, quiet | 0.235 | 0.237 | 0.222 | IF > B1 > LOF |
| 1h, tester_week | 0.197 | 0.161 | 0.108 | B1 > IF > LOF |
| 1h, unrelated_families | 0.201 | 0.186 | 0.102 | B1 > IF > LOF |
| 24h, base | 0.298 | 0.137 | 0.279 | B1 > LOF > IF |
| 24h, busy | 0.201 | 0.069 | 0.240 | LOF > B1 > IF |
| 24h, night_owls | 0.304 | 0.107 | 0.244 | B1 > LOF > IF |
| 24h, quiet | 0.365 | 0.223 | 0.251 | B1 > LOF > IF |
| 24h, tester_week | 0.271 | 0.149 | 0.201 | B1 > LOF > IF |
| 24h, unrelated_families | 0.307 | 0.137 | 0.174 | B1 > LOF > IF |


## With and without read events (base setting, PR-AUC)

| Window, method | mean, with reads | mean, without reads | S1, with reads | S1, without reads |
|---|---|---|---|---|
| 1h, B1 static rules | 0.213 | 0.112 | 0.596 | 0.000 |
| 1h, B2 Isolation Forest | 0.124 | 0.081 | 0.084 | 0.001 |
| 1h, B2 LOF | 0.106 | 0.019 | 0.234 | 0.002 |
| 24h, B1 static rules | 0.298 | 0.212 | 0.524 | 0.001 |
| 24h, B2 Isolation Forest | 0.137 | 0.097 | 0.079 | 0.001 |
| 24h, B2 LOF | 0.279 | 0.051 | 0.738 | 0.003 |
