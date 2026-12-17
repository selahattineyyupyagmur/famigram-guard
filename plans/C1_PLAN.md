# C1 plan, written before any simulator or baseline code (17 December 2026)

This file is committed before the simulator, the baselines and any result, so that the git history shows the order.

## Order of work

1. Smallest useful path first: Famigram-Sim (tuning scenarios only) + **B1 on one seed** -> first number.
2. B2 with Isolation Forest, then LOF.
3. Development seeds 0, 1, 2 and the alternative simulator settings (`sim/configs/assumptions.yaml`).
4. Pseudonymised event log on the Firebase emulator.

## What is dropped if C1 (31 December 2026) slips

Dropped in this order, and reported as dropped:

| Order | Item | Why it can go |
|---|---|---|
| 1 | LOF (B2 keeps Isolation Forest) | Same role as Isolation Forest, slowest of the two |
| 2 | Window length 15 min | 1 h and 24 h already cover short and gradual scenarios |
| 3 | Alternative simulator settings beyond *base* and *tester_week* | Can be repeated in January |
| 4 | Event log in the cloud; emulator version only | No research result depends on it before the pilot |

Never dropped: the simulator, B1, Isolation Forest, the freeze of scenarios, and the rule that S4 and S7 stay untouched.

## Change to the definition of C1

The revised proposal says "telemetry live". **This is a change:** C1 now asks for the event log running on the Firebase
*emulator* with synthetic events. It moves to a separate staging cloud project in January and receives data of real
people only at pilot start (C3), after consent (and ethics approval if required). Reason: logging real users for
research before consent would contradict the consent section of the proposal. Famigram-Sim does not need live data,
so no must-have result is delayed.

## Development protocol (fixed before the first run)

- 8 simulated weeks per seed: weeks 1-4 training (normal only), weeks 5-6 development, **weeks 7-8 reserved** for the
  final evaluation after the configuration freeze (C3). The code refuses to score weeks 7-8 before that.
- Weeks 5-6 are split by family: half of the families (normal only) calibrate thresholds, the other half receive the
  injected attacks and are scored. No family is in both halves.
- Development seeds: 0, 1, 2. Seeds 100-109 are reserved for the final 10-seed run and are not generated before C3.
- Only S1, S2, S3, S5, S6 and S8 are injected. Asking the code for S4 or S7 raises an error.
- First run uses default settings, not tuned ones: B1 threshold percentile 99.5; Isolation Forest 100 trees; LOF k = 20;
  windows 1 h and 24 h. The random search (30 configurations x 3 seeds, equal for all methods) comes in C2.
- Metrics: PR-AUC per scenario (positives of that scenario against all normal windows) and their unweighted mean,
  recall at 1% FPR (threshold from the calibration half), false alerts per 1,000 user-days. The chance level of PR-AUC
  (share of positive windows) is always shown next to it.
- These are **development numbers**. They are not evidence for RQ1-RQ3.
