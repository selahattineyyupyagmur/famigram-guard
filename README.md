# Famigram Guard — research repository

Graduation project (Fall 2026), Selahattin Eyyüp Yağmur.
*Famigram Guard: A Privacy-Preserving Trust and Safety Framework for Private Family Social Networks, with
Family-Context Anomaly Detection of Misuse and Overuse.*

This repository holds the **research artefacts** of the project. The Famigram application itself (Flutter client,
Cloud Functions, security rules) lives in a separate private repository; it is a product under development and is
not published. Everything needed to check the research claims (frozen scenarios, schema, test summaries, simulator,
baselines and FCAD) is kept here.

| Folder | Content | Status |
|---|---|---|
| `scenarios/` | Attack-scenario specifications S1–S8 on a fixed template; held-out S4 and S7; brief for external authors | **Frozen (checkpoint C0)** |
| `scenarios/external/received/` | Eight external scenarios X1-X8 as received, with `PROVENANCE.md`; all held out. Numbers for open ranges: `../FIXED_NUMBERS.yaml` | Frozen 17 Dec 2026 |
| `schema/` | Telemetry event schema v0 — the only input scenario authors may use | Frozen with the scenarios |
| `FREEZE.md` | SHA-256 of every frozen file | C0 |
| `plans/` | C1 plan with drop order, plan for reporting held-out results (written before the code); `SCOPE_AND_SCHEDULE_CHANGE.md` has the current dates | 17 Dec 2026 |
| `sim/` | Famigram-Sim: normal behaviour, injection of the six tuning scenarios; all assumptions in `sim/configs/assumptions.yaml` | Running |
| `baselines/` | B1 static rules, B2 Isolation Forest and LOF, B4 Tuor-style LSTM (`deep.py`); B3 DeepLog is in `fcad/sequence.py`, because it shares the sequence code | Running, default settings |
| `experiments/`, `results/` | Development runs on weeks 5-6; **all methods: `results/fcad_dev_v2/SUMMARY.md`** (simulator version 2); `results/fcad_dev/` has the numbers of the Round 2 draft (version 1, see `docs/S5_ARTEFACT.md`); first baseline run: `results/dev/SUMMARY.md` | Development numbers only |
| `telemetry/` | Pseudonymised event record (HMAC ids, no content, 30-day expiry) with unit tests; `emulator/`: demo project, end to end on the Firebase emulator (`docs/EVENT_LOG_ON_EMULATOR.md`) | Runs on the emulator, not connected to any app |
| `docs/` | Calibration, labelling rules, unused draft consent text (the pilot was dropped) | Drafts |
| `evidence/` | Dated test summaries for Rounds 1 and 2 | 5 and 17 Dec 2026 |
| `configs/` | `FINAL_CONFIG.json`: frozen configuration after the search with the same budget for every method (`plans/TUNING_PLAN.md`, `docs/TUNING_RESULT.md`, `results/tuning/`); SHA-256 in `FINAL_CONFIG.sha256` | **Frozen 18 Dec 2026** |
| `fcad/` | FCAD: `METHOD.md` (written before its first result), reference frames, sequence model | Running, not tuned |

## Reproduce the development runs

```bash
pip install -r requirements.txt
python -m pytest -q                        # freeze hashes, scenario numbers, held-out lock, determinism
python -m experiments.run_dev --seeds 0 1 2 --settings all --reads both --out results/dev
python -m experiments.summarise
# all methods including FCAD (about 15 minutes on a laptop; scores are cached in cache/)
python -m experiments.scores --seeds 0 1 2 --settings base no_heartbeats quiet tester_week night_owls unrelated_families busy
python -m experiments.evaluate --settings base no_heartbeats quiet tester_week night_owls unrelated_families busy --out results/fcad_dev_v2
python -m experiments.summarise_fcad results/fcad_dev_v2
python -m experiments.tune compute            # hyper-parameter search, about 75 minutes on a 16-thread laptop
python -m experiments.tune select
python -m experiments.summarise_tuning
node --test telemetry/test/event_log.test.mjs
node telemetry/emulator/run.mjs            # needs Java and the Firebase CLI
```

S4, S7 and X1-X8 cannot be injected and the final seeds cannot be run before checkpoint C3; the code refuses both.

## Freeze rule

Files listed in `FREEZE.md` are not edited after the freeze commit. A needed change is made as a *new* file
(e.g. `S3_spam_burst.v2.yaml`) with a written reason, and both versions are reported. Anyone can check integrity:

```bash
git log --follow scenarios/                 # first commit = freeze commit
sha256sum -c FREEZE.sha256 EXTERNAL.sha256 EXTERNAL_NUMBERS.sha256 FINAL_CONFIG.sha256  # every line must say OK
```
